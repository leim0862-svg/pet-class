package com.petvoice.ui.instant

import android.Manifest
import android.content.pm.PackageManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Pets
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.petvoice.data.model.Pet
import com.petvoice.ui.components.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun InstantTranslateScreen(
    viewModel: InstantTranslateViewModel = androidx.lifecycle.viewmodel.compose.viewModel(),
    onNavigateToPets: () -> Unit = {}
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val context = LocalContext.current
    val scrollState = rememberScrollState()

    val permissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) {
            viewModel.startRecording()
        } else {
            viewModel.setRecordingPermissionRequired()
        }
    }

    LaunchedEffect(Unit) {
        viewModel.loadPets()
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        "宠物语音翻译器",
                        fontWeight = FontWeight.Bold
                    )
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primary,
                    titleContentColor = MaterialTheme.colorScheme.onPrimary
                )
            )
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .verticalScroll(scrollState)
                .padding(horizontal = 16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Spacer(modifier = Modifier.height(16.dp))

            // Error banner
            uiState.errorMessage?.let { error ->
                ErrorBanner(
                    message = error,
                    onDismiss = { viewModel.clearError() }
                )
                Spacer(modifier = Modifier.height(8.dp))
            }

            // Pet selector
            PetSelector(
                pets = uiState.pets,
                selectedPet = uiState.selectedPet,
                isLoading = uiState.isLoadingPets,
                onSelectPet = { viewModel.selectPet(it) },
                onAddPet = onNavigateToPets
            )

            Spacer(modifier = Modifier.height(16.dp))

            // Record button
            RecordButton(
                isRecording = uiState.recordingState is RecordingState.Recording,
                onClick = {
                    if (uiState.recordingState is RecordingState.Recording) {
                        viewModel.stopRecording()
                    } else {
                        val hasPermission = ContextCompat.checkSelfPermission(
                            context, Manifest.permission.RECORD_AUDIO
                        ) == PackageManager.PERMISSION_GRANTED
                        if (hasPermission) {
                            viewModel.startRecording()
                        } else {
                            permissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
                        }
                    }
                },
                enabled = !uiState.isAnalyzing
            )

            // Duration display while recording
            if (uiState.recordingState is RecordingState.Recording) {
                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = formatDuration(uiState.audioDurationSeconds),
                    style = MaterialTheme.typography.titleLarge,
                    color = MaterialTheme.colorScheme.error
                )
            }

            Spacer(modifier = Modifier.height(16.dp))

            // Audio preview card
            if (uiState.recordingState is RecordingState.Recorded) {
                AudioPreviewCard(
                    filePath = (uiState.recordingState as RecordingState.Recorded).filePath,
                    durationSeconds = uiState.audioDurationSeconds,
                    isPlaying = uiState.isPlayingAudio,
                    onPlayClick = {
                        if (uiState.isPlayingAudio) viewModel.stopPlayingAudio() else viewModel.playAudio()
                    },
                    onDeleteClick = { viewModel.clearResult() }
                )

                Spacer(modifier = Modifier.height(12.dp))

                // Scene text input
                OutlinedTextField(
                    value = uiState.sceneText,
                    onValueChange = { viewModel.updateSceneText(it) },
                    label = { Text("场景描述（可选）") },
                    placeholder = { Text("例如：吃饭时、散步中...") },
                    modifier = Modifier.fillMaxWidth(),
                    maxLines = 2,
                    shape = RoundedCornerShape(12.dp)
                )

                Spacer(modifier = Modifier.height(12.dp))

                // Analyze button
                Button(
                    onClick = { viewModel.analyzeAudio() },
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(48.dp),
                    enabled = !uiState.isAnalyzing,
                    shape = RoundedCornerShape(12.dp)
                ) {
                    if (uiState.isAnalyzing) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(24.dp),
                            color = MaterialTheme.colorScheme.onPrimary,
                            strokeWidth = 2.dp
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text("分析中...")
                    } else {
                        Text("开始翻译", style = MaterialTheme.typography.titleMedium)
                    }
                }
            }

            // Analysis result
            uiState.analysisResult?.let { result ->
                Spacer(modifier = Modifier.height(16.dp))
                AnalysisResultCard(result = result)

                Spacer(modifier = Modifier.height(12.dp))
                FeedbackSection(
                    analysisId = result.analysisId,
                    feedbackSubmitted = uiState.feedbackSubmitted,
                    onSubmitFeedback = { type, comment -> viewModel.submitFeedback(type, comment) }
                )
            }

            Spacer(modifier = Modifier.height(32.dp))
        }
    }
}

@Composable
private fun PetSelector(
    pets: List<Pet>,
    selectedPet: Pet?,
    isLoading: Boolean,
    onSelectPet: (Pet) -> Unit,
    onAddPet: () -> Unit
) {
    Column(modifier = Modifier.fillMaxWidth()) {
        Text(
            text = "选择宠物",
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.SemiBold
        )
        Spacer(modifier = Modifier.height(8.dp))

        if (isLoading) {
            LinearProgressIndicator(modifier = Modifier.fillMaxWidth())
        } else if (pets.isEmpty()) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant
                )
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { onAddPet() }
                        .padding(16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.Center
                ) {
                    Icon(
                        imageVector = Icons.Default.Pets,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.primary
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text("还没有宠物档案，点击添加")
                }
            }
        } else {
            Row(
                modifier = Modifier.horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                pets.forEach { pet ->
                    PetChip(
                        pet = pet,
                        isSelected = pet.id == selectedPet?.id,
                        onClick = { onSelectPet(pet) }
                    )
                }
                // Add button
                OutlinedCard(
                    modifier = Modifier.clickable { onAddPet() }
                ) {
                    Row(
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text("+", style = MaterialTheme.typography.titleMedium)
                    }
                }
            }
        }
    }
}

@Composable
private fun PetChip(
    pet: Pet,
    isSelected: Boolean,
    onClick: () -> Unit
) {
    val colors = if (isSelected) {
        CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primary)
    } else {
        CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
    }
    val contentColor = if (isSelected) {
        MaterialTheme.colorScheme.onPrimary
    } else {
        MaterialTheme.colorScheme.onSurface
    }

    Card(
        modifier = Modifier.clickable { onClick() },
        colors = colors
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(
                imageVector = Icons.Default.Pets,
                contentDescription = null,
                tint = contentColor,
                modifier = Modifier.size(18.dp)
            )
            Spacer(modifier = Modifier.width(4.dp))
            Text(
                text = pet.name,
                style = MaterialTheme.typography.bodyMedium,
                color = contentColor
            )
        }
    }
}

@Composable
private fun FeedbackSection(
    analysisId: String,
    feedbackSubmitted: Boolean,
    onSubmitFeedback: (String, String?) -> Unit
) {
    var showCorrectionForm by remember { mutableStateOf(false) }
    var comment by remember { mutableStateOf("") }

    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        )
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                text = "反馈",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.SemiBold
            )
            Spacer(modifier = Modifier.height(8.dp))

            if (feedbackSubmitted) {
                Text(
                    text = "感谢您的反馈！",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.primary
                )
            } else {
                Text("这个翻译结果准确吗？", style = MaterialTheme.typography.bodyMedium)
                Spacer(modifier = Modifier.height(8.dp))

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    OutlinedButton(
                        onClick = {
                            onSubmitFeedback("accurate", null)
                        },
                        modifier = Modifier.weight(1f)
                    ) {
                        Text("准确")
                    }
                    OutlinedButton(
                        onClick = {
                            showCorrectionForm = true
                        },
                        modifier = Modifier.weight(1f),
                        colors = ButtonDefaults.outlinedButtonColors(
                            contentColor = MaterialTheme.colorScheme.error
                        )
                    ) {
                        Text("不准确")
                    }
                    OutlinedButton(
                        onClick = {
                            onSubmitFeedback("uncertain", null)
                        },
                        modifier = Modifier.weight(1f)
                    ) {
                        Text("不确定")
                    }
                }

                if (showCorrectionForm) {
                    Spacer(modifier = Modifier.height(12.dp))
                    OutlinedTextField(
                        value = comment,
                        onValueChange = { comment = it },
                        label = { Text("请描述正确的结果（可选）") },
                        modifier = Modifier.fillMaxWidth(),
                        maxLines = 3,
                        shape = RoundedCornerShape(8.dp)
                    )
                    Spacer(modifier = Modifier.height(8.dp))
                    Button(
                        onClick = {
                            onSubmitFeedback("inaccurate", comment.ifBlank { null })
                        },
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Text("提交反馈")
                    }
                }
            }
        }
    }
}

private fun formatDuration(seconds: Int): String {
    val mins = seconds / 60
    val secs = seconds % 60
    return String.format("%02d:%02d", mins, secs)
}
