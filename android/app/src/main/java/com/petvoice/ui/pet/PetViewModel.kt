package com.petvoice.ui.pet

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.petvoice.data.model.Pet
import com.petvoice.data.model.dto.UpdatePetRequestDto
import com.petvoice.data.repository.PetRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class PetListUiState(
    val pets: List<Pet> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val deleteSuccess: Boolean = false
)

data class PetEditUiState(
    val id: Long? = null,
    val name: String = "",
    val petType: String = "dog",
    val breed: String = "",
    val age: String = "",
    val gender: String = "",
    val personalityTags: String = "",
    val commonBehaviors: String = "",
    val isDefault: Boolean = false,
    val isSaving: Boolean = false,
    val isEditing: Boolean = false,
    val saveSuccess: Boolean = false,
    val errorMessage: String? = null
)

class PetViewModel(application: Application) : AndroidViewModel(application) {

    private val repository = PetRepository()

    private val _listState = MutableStateFlow(PetListUiState())
    val listState: StateFlow<PetListUiState> = _listState.asStateFlow()

    private val _editState = MutableStateFlow(PetEditUiState())
    val editState: StateFlow<PetEditUiState> = _editState.asStateFlow()

    fun loadPets() {
        viewModelScope.launch {
            _listState.value = _listState.value.copy(isLoading = true, errorMessage = null)
            try {
                val pets = repository.getPets()
                _listState.value = _listState.value.copy(pets = pets, isLoading = false)
            } catch (e: Exception) {
                _listState.value = _listState.value.copy(
                    isLoading = false,
                    errorMessage = "加载宠物列表失败: ${e.message}"
                )
            }
        }
    }

    fun deletePet(id: Long) {
        viewModelScope.launch {
            try {
                repository.deletePet(id)
                _listState.value = _listState.value.copy(deleteSuccess = true)
                loadPets()
            } catch (e: Exception) {
                _listState.value = _listState.value.copy(
                    errorMessage = "删除失败: ${e.message}"
                )
            }
        }
    }

    fun clearListError() {
        _listState.value = _listState.value.copy(errorMessage = null, deleteSuccess = false)
    }

    fun initForNew() {
        _editState.value = PetEditUiState(isEditing = false)
    }

    fun initForEdit(pet: Pet) {
        _editState.value = PetEditUiState(
            id = pet.id,
            name = pet.name,
            petType = pet.petType,
            breed = pet.breed ?: "",
            age = pet.age?.toString() ?: "",
            gender = pet.gender ?: "",
            personalityTags = pet.personalityTags.joinToString(", "),
            commonBehaviors = pet.commonBehaviors.joinToString(", "),
            isDefault = pet.isDefault,
            isEditing = true
        )
    }

    fun updateName(name: String) {
        _editState.value = _editState.value.copy(name = name)
    }

    fun updatePetType(type: String) {
        _editState.value = _editState.value.copy(petType = type)
    }

    fun updateBreed(breed: String) {
        _editState.value = _editState.value.copy(breed = breed)
    }

    fun updateAge(age: String) {
        _editState.value = _editState.value.copy(age = age)
    }

    fun updateGender(gender: String) {
        _editState.value = _editState.value.copy(gender = gender)
    }

    fun updatePersonalityTags(tags: String) {
        _editState.value = _editState.value.copy(personalityTags = tags)
    }

    fun updateCommonBehaviors(behaviors: String) {
        _editState.value = _editState.value.copy(commonBehaviors = behaviors)
    }

    fun updateIsDefault(isDefault: Boolean) {
        _editState.value = _editState.value.copy(isDefault = isDefault)
    }

    fun savePet() {
        val state = _editState.value
        if (state.name.isBlank()) {
            _editState.value = state.copy(errorMessage = "请输入宠物名称")
            return
        }

        _editState.value = state.copy(isSaving = true, errorMessage = null)

        viewModelScope.launch {
            try {
                val tags = state.personalityTags
                    .split(",")
                    .map { it.trim() }
                    .filter { it.isNotEmpty() }
                val behaviors = state.commonBehaviors
                    .split(",")
                    .map { it.trim() }
                    .filter { it.isNotEmpty() }
                val age = state.age.toIntOrNull()

                if (state.isEditing && state.id != null) {
                    repository.updatePet(
                        id = state.id,
                        request = UpdatePetRequestDto(
                            name = state.name,
                            petType = state.petType,
                            breed = state.breed.ifBlank { null },
                            age = age,
                            gender = state.gender.ifBlank { null },
                            personalityTags = tags.ifEmpty { null },
                            commonBehaviors = behaviors.ifEmpty { null },
                            isDefault = state.isDefault
                        )
                    )
                } else {
                    repository.createPet(
                        name = state.name,
                        petType = state.petType,
                        breed = state.breed.ifBlank { null },
                        age = age,
                        gender = state.gender.ifBlank { null },
                        personalityTags = tags.ifEmpty { null },
                        commonBehaviors = behaviors.ifEmpty { null },
                        isDefault = state.isDefault
                    )
                }
                _editState.value = _editState.value.copy(isSaving = false, saveSuccess = true)
            } catch (e: Exception) {
                _editState.value = _editState.value.copy(
                    isSaving = false,
                    errorMessage = "保存失败: ${e.message}"
                )
            }
        }
    }

    fun clearEditError() {
        _editState.value = _editState.value.copy(errorMessage = null)
    }
}
