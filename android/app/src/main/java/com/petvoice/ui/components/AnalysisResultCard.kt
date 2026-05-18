package com.petvoice.ui.components

import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.petvoice.data.model.AnalysisResult

@Composable
fun AnalysisResultCard(
    result: AnalysisResult,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp)
        ) {
            // Header
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.fillMaxWidth()
            ) {
                Icon(
                    imageVector = Icons.Default.CheckCircle,
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.primary
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = "分析结果",
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold
                )
            }

            Spacer(modifier = Modifier.height(16.dp))

            // Species & Sound Type
            ResultRow("检测物种", result.detectedSpecies)
            ResultRow("声音类型", result.soundType)
            ResultRow("情绪", result.emotion)
            ResultRow("意图", result.intent)

            // Confidence
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text(
                    text = "置信度:",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                Spacer(modifier = Modifier.width(8.dp))
                LinearProgressIndicator(
                    progress = { result.confidence.toFloat() },
                    modifier = Modifier
                        .weight(1f)
                        .height(8.dp),
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = result.confidenceText,
                    style = MaterialTheme.typography.bodyMedium,
                    color = getConfidenceColor(result.confidence)
                )
            }

            Spacer(modifier = Modifier.height(12.dp))

            // Audio Quality
            ResultRow("音频质量", result.audioQuality)

            // Summary
            HorizontalDivider(modifier = Modifier.padding(vertical = 8.dp))
            Text(
                text = "总结",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.SemiBold
            )
            Text(
                text = result.summary,
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(top = 4.dp)
            )

            // Possible Meanings
            if (result.possibleMeanings.isNotEmpty()) {
                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = "可能的含义",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold
                )
                result.possibleMeanings.forEach { meaning ->
                    Row(modifier = Modifier.padding(start = 8.dp, top = 2.dp)) {
                        Text("• ", style = MaterialTheme.typography.bodyMedium)
                        Text(meaning, style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }

            // Suggestions
            if (result.suggestions.isNotEmpty()) {
                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = "建议",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold
                )
                result.suggestions.forEach { suggestion ->
                    Row(modifier = Modifier.padding(start = 8.dp, top = 2.dp)) {
                        Text("• ", style = MaterialTheme.typography.bodyMedium)
                        Text(suggestion, style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }

            // Risk Notice
            if (!result.riskNotice.isNullOrEmpty()) {
                Spacer(modifier = Modifier.height(12.dp))
                Card(
                    colors = CardDefaults.cardColors(
                        containerColor = Color(0xFFFFEBEE)
                    )
                ) {
                    Row(
                        modifier = Modifier.padding(12.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Icon(
                            imageVector = Icons.Default.Warning,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.error
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = result.riskNotice,
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.error
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun ResultRow(label: String, value: String) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 2.dp)
    ) {
        Text(
            text = "$label:",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.width(80.dp)
        )
        Text(
            text = value,
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.Medium
        )
    }
}

private fun getConfidenceColor(confidence: Double): Color {
    return when {
        confidence >= 0.8 -> Color(0xFF4CAF50)
        confidence >= 0.5 -> Color(0xFFFF9800)
        else -> Color(0xFFF44336)
    }
}
