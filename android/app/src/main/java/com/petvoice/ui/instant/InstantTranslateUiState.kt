package com.petvoice.ui.instant

import com.petvoice.data.model.AnalysisResult
import com.petvoice.data.model.Pet

data class InstantTranslateUiState(
    val selectedPet: Pet? = null,
    val pets: List<Pet> = emptyList(),
    val recordingState: RecordingState = RecordingState.Idle,
    val audioFilePath: String? = null,
    val audioDurationSeconds: Int = 0,
    val sceneText: String = "",
    val analysisResult: AnalysisResult? = null,
    val isAnalyzing: Boolean = false,
    val isPlayingAudio: Boolean = false,
    val errorMessage: String? = null,
    val feedbackSubmitted: Boolean = false,
    val feedbackExpanded: Boolean = false,
    val isLoadingPets: Boolean = false
)

sealed class RecordingState {
    data object Idle : RecordingState()
    data object PermissionRequired : RecordingState()
    data object Recording : RecordingState()
    data class Recorded(val filePath: String, val durationSeconds: Int) : RecordingState()
    data class Error(val message: String) : RecordingState()
}
