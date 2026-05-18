package com.petvoice.core.network

import com.petvoice.data.model.dto.*
import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.http.*

interface ApiService {

    @Multipart
    @POST("/api/v1/analyze")
    suspend fun analyzeAudio(
        @Part file: MultipartBody.Part,
        @Part("pet_id") petId: RequestBody?,
        @Part("pet_type_hint") petTypeHint: RequestBody?,
        @Part("scene_text") sceneText: RequestBody?
    ): AnalysisResponseDto

    @GET("/api/v1/pets")
    suspend fun getPets(): List<PetDto>

    @POST("/api/v1/pets")
    suspend fun createPet(@Body request: CreatePetRequestDto): PetDto

    @PUT("/api/v1/pets/{id}")
    suspend fun updatePet(@Path("id") id: Long, @Body request: UpdatePetRequestDto): PetDto

    @DELETE("/api/v1/pets/{id}")
    suspend fun deletePet(@Path("id") id: Long): retrofit2.Response<Unit>

    @POST("/api/v1/feedbacks")
    suspend fun submitFeedback(@Body request: FeedbackRequestDto): FeedbackResponseDto

    @GET("/api/v1/history")
    suspend fun getHistory(
        @Query("pet_id") petId: Long?,
        @Query("limit") limit: Int,
        @Query("offset") offset: Int
    ): HistoryPageDto

    @GET("/api/v1/history/{id}")
    suspend fun getHistoryDetail(@Path("id") id: Long): HistoryDetailDto

    @Streaming
    @GET("/api/v1/audios/{id}")
    suspend fun getAudio(@Path("id") id: Long): retrofit2.Response<okhttp3.ResponseBody>

    @GET("/health")
    suspend fun checkHealth(): HealthResponseDto
}
