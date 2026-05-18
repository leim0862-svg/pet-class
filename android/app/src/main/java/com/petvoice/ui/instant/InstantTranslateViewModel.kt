package com.petvoice.ui.instant

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.petvoice.core.audio.AudioPlayerManager
import com.petvoice.core.audio.AudioRecorderManager
import com.petvoice.core.network.ApiClient
import com.petvoice.data.model.AnalysisResult
import com.petvoice.data.model.Pet
import com.petvoice.data.repository.AnalysisRepository
import com.petvoice.data.repository.FeedbackRepository
import com.petvoice.data.repository.PetRepository
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import java.io.File

class InstantTranslateViewModel(application: Application) : AndroidViewModel(application) {

    private val petRepository = PetRepository()
    private val analysisRepository = AnalysisRepository()
    private val feedbackRepository = FeedbackRepository()
    private val audioRecorder = AudioRecorderManager(application)
    private val audioPlayer = AudioPlayerManager()

    private val _uiState = MutableStateFlow(InstantTranslateUiState())
    val uiState: StateFlow<InstantTranslateUiState> = _uiState.asStateFlow()

    private var durationUpdateJob: Job? = null

    init {
        loadPets()
    }

    fun loadPets() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoadingPets = true)
            try {
                val pets = petRepository.getPets()
                val defaultPet = pets.firstOrNull { it.isDefault }
                _uiState.value = _uiState.value.copy(
                    pets = pets,
                    selectedPet = _uiState.value.selectedPet ?: defaultPet ?: pets.firstOrNull(),
                    isLoadingPets = false
                )
            } catch (e: Exception) {
                _uiState.value = _uiState.value.copy(
                    isLoadingPets = false,
                    errorMessage = "加载宠物列表失败: ${e.message}"
                )
            }
        }
    }

    fun selectPet(pet: Pet) {
        _uiState.value = _uiState.value.copy(selectedPet = pet)
    }

    fun startRecording() {
        try {
            val file = audioRecorder.startRecording()
            _uiState.value = _uiState.value.copy(
                recordingState = RecordingState.Recording,
                audioFilePath = null,
                audioDurationSeconds = 0,
                analysisResult = null,
                errorMessage = null,
                feedbackSubmitted = false,
                feedbackExpanded = false
            )
            startDurationUpdates()
        } catch (e: Exception) {
            _uiState.value = _uiState.value.copy(
                recordingState = RecordingState.Error("录音失败: ${e.message}")
            )
        }
    }

    fun stopRecording() {
        durationUpdateJob?.cancel()
        val file = audioRecorder.stopRecording()
        if (file != null && file.exists()) {
            _uiState.value = _uiState.value.copy(
                recordingState = RecordingState.Recorded(file.absolutePath, _uiState.value.audioDurationSeconds),
                audioFilePath = file.absolutePath
            )
        } else {
            _uiState.value = _uiState.value.copy(
                recordingState = RecordingState.Idle,
                errorMessage = "录音时间太短，请重试"
            )
        }
    }

    fun cancelRecording() {
        durationUpdateJob?.cancel()
        audioRecorder.cancelRecording()
        _uiState.value = _uiState.value.copy(
            recordingState = RecordingState.Idle,
            audioFilePath = null,
            audioDurationSeconds = 0
        )
    }

    private fun startDurationUpdates() {
        durationUpdateJob?.cancel()
        durationUpdateJob = viewModelScope.launch {
            while (isActive) {
                delay(1000)
                val duration = audioRecorder.getRecordingDurationSeconds()
                _uiState.value = _uiState.value.copy(audioDurationSeconds = duration)
            }
        }
    }

    fun analyzeAudio() {
        val filePath = _uiState.value.audioFilePath ?: return
        val file = File(filePath)
        if (!file.exists()) return

        _uiState.value = _uiState.value.copy(isAnalyzing = true, errorMessage = null)

        viewModelScope.launch {
            try {
                val result = analysisRepository.analyzeAudio(
                    file = file,
                    petId = _uiState.value.selectedPet?.id,
                    petTypeHint = _uiState.value.selectedPet?.petType,
                    sceneText = _uiState.value.sceneText.ifBlank { null }
                )
                _uiState.value = _uiState.value.copy(
                    analysisResult = result,
                    isAnalyzing = false,
                    feedbackSubmitted = false,
                    feedbackExpanded = true
                )
            } catch (e: Exception) {
                _uiState.value = _uiState.value.copy(
                    isAnalyzing = false,
                    errorMessage = "分析失败: ${e.message}"
                )
            }
        }
    }

    fun playAudio() {
        val filePath = _uiState.value.audioFilePath ?: return
        val file = File(filePath)
        if (!file.exists()) return

        audioPlayer.playFile(file) {
            _uiState.value = _uiState.value.copy(isPlayingAudio = false)
        }
        _uiState.value = _uiState.value.copy(isPlayingAudio = true)
    }

    fun stopPlayingAudio() {
        audioPlayer.stop()
        _uiState.value = _uiState.value.copy(isPlayingAudio = false)
    }

    fun submitFeedback(feedbackType: String, comment: String?) {
        val result = _uiState.value.analysisResult ?: return
        viewModelScope.launch {
            feedbackRepository.submitFeedback(
                analysisResultId = result.analysisId,
                feedbackType = feedbackType,
                comment = comment
            ).onSuccess {
                _uiState.value = _uiState.value.copy(feedbackSubmitted = true)
            }.onFailure { e ->
                _uiState.value = _uiState.value.copy(errorMessage = "反馈提交失败: ${e.message}")
            }
        }
    }

    fun updateSceneText(text: String) {
        _uiState.value = _uiState.value.copy(sceneText = text)
    }

    fun clearError() {
        _uiState.value = _uiState.value.copy(errorMessage = null)
    }

    fun clearResult() {
        _uiState.value = _uiState.value.copy(
            recordingState = RecordingState.Idle,
            audioFilePath = null,
            audioDurationSeconds = 0,
            analysisResult = null,
            sceneText = "",
            feedbackSubmitted = false,
            feedbackExpanded = false,
            isPlayingAudio = false
        )
        audioPlayer.stop()
    }

    fun setRecordingPermissionRequired() {
        _uiState.value = _uiState.value.copy(
            recordingState = RecordingState.PermissionRequired
        )
    }

    override fun onCleared() {
        super.onCleared()
        durationUpdateJob?.cancel()
        audioRecorder.cancelRecording()
        audioPlayer.release()
    }
}
