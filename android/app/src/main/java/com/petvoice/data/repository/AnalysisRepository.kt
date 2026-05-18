package com.petvoice.data.repository

import com.petvoice.core.network.ApiClient
import com.petvoice.data.model.AnalysisResult
import com.petvoice.data.model.dto.toDomain
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File

class AnalysisRepository {

    private val apiService get() = ApiClient.createApiService()

    suspend fun analyzeAudio(
        file: File,
        petId: Long?,
        petTypeHint: String?,
        sceneText: String?
    ): AnalysisResult {
        val requestBody = file.asRequestBody("audio/mp4".toMediaTypeOrNull())
        val filePart = MultipartBody.Part.createFormData("file", file.name, requestBody)

        val petIdPart = petId?.toString()?.toRequestBody("text/plain".toMediaTypeOrNull())
        val petTypeHintPart = petTypeHint?.toRequestBody("text/plain".toMediaTypeOrNull())
        val sceneTextPart = sceneText?.toRequestBody("text/plain".toMediaTypeOrNull())

        val response = apiService.analyzeAudio(
            file = filePart,
            petId = petIdPart,
            petTypeHint = petTypeHintPart,
            sceneText = sceneTextPart
        )
        return response.toDomain()
    }
}
