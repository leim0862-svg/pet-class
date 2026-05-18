package com.petvoice.data.repository

import com.petvoice.core.network.ApiClient
import com.petvoice.data.model.dto.FeedbackRequestDto

class FeedbackRepository {

    private val apiService get() = ApiClient.createApiService()

    suspend fun submitFeedback(
        analysisResultId: String,
        feedbackType: String,
        correctedSpecies: String? = null,
        correctedSoundType: String? = null,
        correctedIntent: String? = null,
        comment: String? = null
    ): Result<Long> {
        return try {
            val request = FeedbackRequestDto(
                analysisResultId = analysisResultId,
                feedbackType = feedbackType,
                correctedSpecies = correctedSpecies,
                correctedSoundType = correctedSoundType,
                correctedIntent = correctedIntent,
                comment = comment
            )
            val response = apiService.submitFeedback(request)
            Result.success(response.id)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
