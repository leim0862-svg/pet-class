package com.petvoice.data.model.dto

import com.google.gson.annotations.SerializedName

data class FeedbackRequestDto(
    @SerializedName("analysis_result_id")
    val analysisResultId: String,
    @SerializedName("feedback_type")
    val feedbackType: String,
    @SerializedName("corrected_species")
    val correctedSpecies: String? = null,
    @SerializedName("corrected_sound_type")
    val correctedSoundType: String? = null,
    @SerializedName("corrected_intent")
    val correctedIntent: String? = null,
    val comment: String? = null
)

data class FeedbackResponseDto(
    val id: Long,
    val message: String
)
