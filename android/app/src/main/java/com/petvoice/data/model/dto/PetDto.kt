package com.petvoice.data.model.dto

import com.google.gson.annotations.SerializedName
import com.petvoice.data.model.Pet

data class PetDto(
    val id: Long,
    val name: String,
    @SerializedName("pet_type")
    val petType: String,
    val breed: String? = null,
    val age: Int? = null,
    val gender: String? = null,
    @SerializedName("personality_tags")
    val personalityTags: List<String>? = emptyList(),
    @SerializedName("common_behaviors")
    val commonBehaviors: List<String>? = emptyList(),
    @SerializedName("is_default")
    val isDefault: Boolean = false,
    @SerializedName("created_at")
    val createdAt: String? = null,
    @SerializedName("updated_at")
    val updatedAt: String? = null
)

fun PetDto.toDomain(): Pet = Pet(
    id = id,
    name = name,
    petType = petType,
    breed = breed,
    age = age,
    gender = gender,
    personalityTags = personalityTags ?: emptyList(),
    commonBehaviors = commonBehaviors ?: emptyList(),
    isDefault = isDefault,
    createdAt = createdAt,
    updatedAt = updatedAt
)

data class CreatePetRequestDto(
    val name: String,
    @SerializedName("pet_type")
    val petType: String,
    val breed: String? = null,
    val age: Int? = null,
    val gender: String? = null,
    @SerializedName("personality_tags")
    val personalityTags: List<String>? = null,
    @SerializedName("common_behaviors")
    val commonBehaviors: List<String>? = null,
    @SerializedName("is_default")
    val isDefault: Boolean = false
)

data class UpdatePetRequestDto(
    val name: String? = null,
    @SerializedName("pet_type")
    val petType: String? = null,
    val breed: String? = null,
    val age: Int? = null,
    val gender: String? = null,
    @SerializedName("personality_tags")
    val personalityTags: List<String>? = null,
    @SerializedName("common_behaviors")
    val commonBehaviors: List<String>? = null,
    @SerializedName("is_default")
    val isDefault: Boolean? = null
)
