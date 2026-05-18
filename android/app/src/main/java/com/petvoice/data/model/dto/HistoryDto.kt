package com.petvoice.data.model.dto

import com.google.gson.annotations.SerializedName
import com.petvoice.data.model.AnalysisResult

data class HistoryPageDto(
    val items: List<HistoryItemDto>,
    val total: Int,
    val limit: Int,
    val offset: Int
)

data class HistoryItemDto(
    val id: Long,
    @SerializedName("pet_id")
    val petId: Long?,
    @SerializedName("pet_name")
    val petName: String?,
    @SerializedName("audio_record_id")
    val audioRecordId: Long?,
    @SerializedName("detected_species")
    val detectedSpecies: String?,
    @SerializedName("sound_type")
    val soundType: String?,
    val emotion: String?,
    val intent: String?,
    val confidence: Double?,
    val summary: String?,
    @SerializedName("created_at")
    val createdAt: String?
)

data class HistoryDetailDto(
    val id: Long,
    @SerializedName("pet_id")
    val petId: Long?,
    @SerializedName("pet_name")
    val petName: String?,
    @SerializedName("audio_record_id")
    val audioRecordId: Long?,
    val analysis: AnalysisResponseDto,
    @SerializedName("created_at")
    val createdAt: String?
)

fun HistoryDetailDto.toAnalysisResult(): AnalysisResult = analysis.toDomain().copy(
    audioRecordId = audioRecordId
)
