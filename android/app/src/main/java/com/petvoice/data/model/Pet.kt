package com.petvoice.data.model

data class Pet(
    val id: Long,
    val name: String,
    val petType: String,
    val breed: String? = null,
    val age: Int? = null,
    val gender: String? = null,
    val personalityTags: List<String> = emptyList(),
    val commonBehaviors: List<String> = emptyList(),
    val isDefault: Boolean = false,
    val createdAt: String? = null,
    val updatedAt: String? = null
)
