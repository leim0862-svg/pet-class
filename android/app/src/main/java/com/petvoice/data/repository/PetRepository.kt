package com.petvoice.data.repository

import com.petvoice.core.network.ApiClient
import com.petvoice.data.model.Pet
import com.petvoice.data.model.dto.CreatePetRequestDto
import com.petvoice.data.model.dto.UpdatePetRequestDto
import com.petvoice.data.model.dto.toDomain

class PetRepository {

    private val apiService get() = ApiClient.createApiService()

    suspend fun getPets(): List<Pet> {
        return apiService.getPets().map { it.toDomain() }
    }

    suspend fun createPet(
        name: String,
        petType: String,
        breed: String?,
        age: Int?,
        gender: String?,
        personalityTags: List<String>?,
        commonBehaviors: List<String>?,
        isDefault: Boolean
    ): Pet {
        val request = CreatePetRequestDto(
            name = name,
            petType = petType,
            breed = breed,
            age = age,
            gender = gender,
            personalityTags = personalityTags,
            commonBehaviors = commonBehaviors,
            isDefault = isDefault
        )
        return apiService.createPet(request).toDomain()
    }

    suspend fun updatePet(id: Long, request: UpdatePetRequestDto): Pet {
        return apiService.updatePet(id, request).toDomain()
    }

    suspend fun deletePet(id: Long): Boolean {
        val response = apiService.deletePet(id)
        return response.isSuccessful
    }
}
