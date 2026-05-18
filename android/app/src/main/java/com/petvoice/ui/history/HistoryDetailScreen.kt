package com.petvoice.ui.history

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.petvoice.ui.components.AnalysisResultCard
import com.petvoice.ui.components.ErrorBanner

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HistoryDetailScreen(
    historyId: Long,
    viewModel: HistoryViewModel = androidx.lifecycle.viewmodel.compose.viewModel(),
    onNavigateBack: () -> Unit = {}
) {
    val detailState by viewModel.detailState.collectAsStateWithLifecycle()
    var isPlaying by remember { mutableStateOf(false) }

    LaunchedEffect(historyId) {
        viewModel.loadHistoryDetail(historyId)
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("分析详情") },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, "返回")
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primary,
                    titleContentColor = MaterialTheme.colorScheme.onPrimary,
                    navigationIconContentColor = MaterialTheme.colorScheme.onPrimary
                )
            )
        }
    ) { paddingValues ->
        if (detailState.isLoading) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(paddingValues),
                contentAlignment = Alignment.Center
            ) {
                CircularProgressIndicator()
            }
        } else if (detailState.errorMessage != null) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(paddingValues)
                    .padding(16.dp),
                contentAlignment = Alignment.Center
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    ErrorBanner(
                        message = detailState.errorMessage!!,
                        onDismiss = { viewModel.clearDetailError() }
                    )
                    Spacer(modifier = Modifier.height(16.dp))
                    Button(onClick = { viewModel.loadHistoryDetail(historyId) }) {
                        Text("重试")
                    }
                }
            }
        } else if (detailState.detail != null) {
            val detail = detailState.detail!!
            val analysisResult = remember(detail) { detail.toAnalysisResult() }

            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(paddingValues)
                    .verticalScroll(rememberScrollState())
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                // Header info
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(
                        containerColor = MaterialTheme.colorScheme.surfaceVariant
                    )
                ) {
                    Column(modifier = Modifier.padding(16.dp)) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            detail.petName?.let {
                                Text(
                                    text = "宠物: $it",
                                    style = MaterialTheme.typography.bodyMedium
                                )
                            }
                            detail.createdAt?.let {
                                Text(
                                    text = it,
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                        }
                    }
                }

                // Audio player
                detail.audioRecordId?.let { audioId ->
                    Card(modifier = Modifier.fillMaxWidth()) {
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(16.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                text = "录音回放",
                                style = MaterialTheme.typography.titleSmall,
                                fontWeight = FontWeight.SemiBold,
                                modifier = Modifier.weight(1f)
                            )
                            IconButton(
                                onClick = {
                                    isPlaying = !isPlaying
                                    // In a real implementation, use AudioPlayerManager with streaming URL
                                }
                            ) {
                                Icon(
                                    imageVector = if (isPlaying) Icons.Default.Stop else Icons.Default.PlayArrow,
                                    contentDescription = if (isPlaying) "停止" else "播放",
                                    tint = MaterialTheme.colorScheme.primary
                                )
                            }
                        }
                    }
                }

                // Analysis result
                AnalysisResultCard(result = analysisResult)

                // Feedback section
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

                        if (detailState.feedbackSubmitted) {
                            Text(
                                text = "感谢您的反馈！",
                                color = MaterialTheme.colorScheme.primary
                            )
                        } else {
                            Text("这个翻译结果准确吗？")
                            Spacer(modifier = Modifier.height(8.dp))
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                OutlinedButton(
                                    onClick = {
                                        viewModel.submitFeedback(
                                            analysisResultId = analysisResult.analysisId,
                                            feedbackType = "accurate",
                                            comment = null
                                        )
                                    },
                                    modifier = Modifier.weight(1f)
                                ) { Text("准确") }

                                OutlinedButton(
                                    onClick = {
                                        viewModel.submitFeedback(
                                            analysisResultId = analysisResult.analysisId,
                                            feedbackType = "inaccurate",
                                            comment = null
                                        )
                                    },
                                    modifier = Modifier.weight(1f),
                                    colors = ButtonDefaults.outlinedButtonColors(
                                        contentColor = MaterialTheme.colorScheme.error
                                    )
                                ) { Text("不准确") }

                                OutlinedButton(
                                    onClick = {
                                        viewModel.submitFeedback(
                                            analysisResultId = analysisResult.analysisId,
                                            feedbackType = "uncertain",
                                            comment = null
                                        )
                                    },
                                    modifier = Modifier.weight(1f)
                                ) { Text("不确定") }
                            }
                        }
                    }
                }

                Spacer(modifier = Modifier.height(32.dp))
            }
        }
    }
}
