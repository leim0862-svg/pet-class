package com.petvoice.data.model

data class AnalysisResult(
    val analysisId: String,
    val audioRecordId: Long? = null,
    val detectedSpecies: String,
    val soundType: String,
    val emotion: String,
    val intent: String,
    val confidence: Double,
    val confidenceText: String,
    val audioQuality: String,
    val summary: String,
    val possibleMeanings: List<String>,
    val suggestions: List<String>,
    val riskNotice: String? = null,
    val createdAt: String? = null
)
