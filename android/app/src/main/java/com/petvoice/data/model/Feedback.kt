package com.petvoice.data.model

data class Feedback(
    val id: Long? = null,
    val analysisResultId: String,
    val feedbackType: String,
    val correctedSpecies: String? = null,
    val correctedSoundType: String? = null,
    val correctedIntent: String? = null,
    val comment: String? = null
)
