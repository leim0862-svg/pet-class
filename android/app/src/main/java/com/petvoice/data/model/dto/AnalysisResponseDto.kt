package com.petvoice.data.model.dto

import com.google.gson.annotations.SerializedName
import com.petvoice.data.model.AnalysisResult

data class AnalysisResponseDto(
    @SerializedName("analysis_id")
    val analysisId: String,
    @SerializedName("audio_record_id")
    val audioRecordId: Long? = null,
    @SerializedName("detected_species")
    val detectedSpecies: String,
    @SerializedName("sound_type")
    val soundType: String,
    val emotion: String,
    val intent: String,
    val confidence: Double,
    @SerializedName("confidence_text")
    val confidenceText: String,
    @SerializedName("audio_quality")
    val audioQuality: String,
    val summary: String,
    @SerializedName("possible_meanings")
    val possibleMeanings: List<String>? = emptyList(),
    val suggestions: List<String>? = emptyList(),
    @SerializedName("risk_notice")
    val riskNotice: String? = null,
    @SerializedName("created_at")
    val createdAt: String? = null
)

fun AnalysisResponseDto.toDomain(): AnalysisResult = AnalysisResult(
    analysisId = analysisId,
    audioRecordId = audioRecordId,
    detectedSpecies = detectedSpecies,
    soundType = soundType,
    emotion = emotion,
    intent = intent,
    confidence = confidence,
    confidenceText = confidenceText,
    audioQuality = audioQuality,
    summary = summary,
    possibleMeanings = possibleMeanings ?: emptyList(),
    suggestions = suggestions ?: emptyList(),
    riskNotice = riskNotice,
    createdAt = createdAt
)

data class HealthResponseDto(
    val status: String
)
