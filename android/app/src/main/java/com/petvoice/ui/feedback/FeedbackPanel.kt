package com.petvoice.ui.feedback

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

/**
 * Feedback panel composable for submitting feedback on analysis results.
 *
 * @param feedbackSubmitted Whether feedback has already been submitted
 * @param onSubmitFeedback Callback with feedbackType and optional comment
 */
@Composable
fun FeedbackPanel(
    feedbackSubmitted: Boolean = false,
    onSubmitFeedback: (feedbackType: String, comment: String?) -> Unit = { _, _ -> }
) {
    var showCorrectionForm by remember { mutableStateOf(false) }
    var comment by remember { mutableStateOf("") }
    var selectedType by remember { mutableStateOf<String?>(null) }

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        )
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                text = "翻译反馈",
                style = MaterialTheme.typography.titleMedium
            )
            Spacer(modifier = Modifier.height(8.dp))

            if (feedbackSubmitted) {
                Text(
                    text = "感谢您的反馈！您的反馈将帮助我们提升翻译质量。",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.primary
                )
            } else {
                Text(
                    text = "这个翻译结果准确吗？",
                    style = MaterialTheme.typography.bodyMedium
                )
                Spacer(modifier = Modifier.height(12.dp))

                // Feedback buttons
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    OutlinedButton(
                        onClick = {
                            selectedType = "accurate"
                            onSubmitFeedback("accurate", null)
                        },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(8.dp)
                    ) {
                        Text("准确")
                    }

                    OutlinedButton(
                        onClick = {
                            selectedType = "inaccurate"
                            showCorrectionForm = true
                        },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(8.dp),
                        colors = ButtonDefaults.outlinedButtonColors(
                            contentColor = MaterialTheme.colorScheme.error
                        )
                    ) {
                        Text("不准确")
                    }

                    OutlinedButton(
                        onClick = {
                            selectedType = "uncertain"
                            onSubmitFeedback("uncertain", null)
                        },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(8.dp)
                    ) {
                        Text("不确定")
                    }
                }

                // Correction form
                if (showCorrectionForm) {
                    Spacer(modifier = Modifier.height(12.dp))
                    OutlinedTextField(
                        value = comment,
                        onValueChange = { comment = it },
                        label = { Text("请描述正确的结果（可选）") },
                        modifier = Modifier.fillMaxWidth(),
                        minLines = 2,
                        maxLines = 4,
                        shape = RoundedCornerShape(8.dp)
                    )
                    Spacer(modifier = Modifier.height(8.dp))
                    Button(
                        onClick = {
                            onSubmitFeedback("inaccurate", comment.ifBlank { null })
                            showCorrectionForm = false
                        },
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(8.dp)
                    ) {
                        Text("提交反馈")
                    }
                }
            }
        }
    }
}
