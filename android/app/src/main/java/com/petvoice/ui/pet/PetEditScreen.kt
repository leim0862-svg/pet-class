package com.petvoice.ui.pet

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PetEditScreen(
    petId: Long? = null,
    viewModel: PetViewModel = androidx.lifecycle.viewmodel.compose.viewModel(),
    onNavigateBack: () -> Unit = {}
) {
    val editState by viewModel.editState.collectAsStateWithLifecycle()
    val scrollState = rememberScrollState()

    LaunchedEffect(petId) {
        if (petId != null) {
            // Load from list state
            val pets = viewModel.listState.value.pets
            val pet = pets.find { it.id == petId }
            if (pet != null) {
                viewModel.initForEdit(pet)
            } else {
                viewModel.initForNew()
            }
        } else {
            viewModel.initForNew()
        }
    }

    // Navigate back on save success
    LaunchedEffect(editState.saveSuccess) {
        if (editState.saveSuccess) {
            onNavigateBack()
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text(if (editState.isEditing) "编辑宠物" else "添加宠物")
                },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, "返回")
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primary,
                    titleContentColor = MaterialTheme.colorScheme.onPrimary,
                    navigationIconContentColor = MaterialTheme.colorScheme.onPrimary
                )
            )
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .verticalScroll(scrollState)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            // Error
            editState.errorMessage?.let { error ->
                Snackbar(
                    action = { TextButton(onClick = { viewModel.clearEditError() }) { Text("关闭") } }
                ) {
                    Text(error)
                }
            }

            // Name
            OutlinedTextField(
                value = editState.name,
                onValueChange = { viewModel.updateName(it) },
                label = { Text("宠物名称 *") },
                placeholder = { Text("例如：旺财") },
                modifier = Modifier.fillMaxWidth(),
                singleLine = true,
                shape = RoundedCornerShape(12.dp)
            )

            // Pet type
            Text(
                text = "宠物类型",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            PetTypeSelector(
                selectedType = editState.petType,
                onTypeSelected = { viewModel.updatePetType(it) }
            )

            // Breed
            OutlinedTextField(
                value = editState.breed,
                onValueChange = { viewModel.updateBreed(it) },
                label = { Text("品种") },
                placeholder = { Text("例如：金毛寻回犬") },
                modifier = Modifier.fillMaxWidth(),
                singleLine = true,
                shape = RoundedCornerShape(12.dp)
            )

            // Age
            OutlinedTextField(
                value = editState.age,
                onValueChange = { viewModel.updateAge(it) },
                label = { Text("年龄") },
                placeholder = { Text("例如：3") },
                modifier = Modifier.fillMaxWidth(),
                singleLine = true,
                shape = RoundedCornerShape(12.dp)
            )

            // Gender
            Text(
                text = "性别",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                listOf("male" to "公", "female" to "母", "unknown" to "未知").forEach { (value, label) ->
                    FilterChip(
                        selected = editState.gender == value,
                        onClick = { viewModel.updateGender(value) },
                        label = { Text(label) }
                    )
                }
            }

            // Personality tags
            OutlinedTextField(
                value = editState.personalityTags,
                onValueChange = { viewModel.updatePersonalityTags(it) },
                label = { Text("性格标签") },
                placeholder = { Text("用逗号分隔，例如：活泼, 友善, 胆小") },
                modifier = Modifier.fillMaxWidth(),
                minLines = 2,
                maxLines = 3,
                shape = RoundedCornerShape(12.dp)
            )

            // Common behaviors
            OutlinedTextField(
                value = editState.commonBehaviors,
                onValueChange = { viewModel.updateCommonBehaviors(it) },
                label = { Text("常见行为") },
                placeholder = { Text("用逗号分隔，例如：摇尾巴, 闻东西, 打滚") },
                modifier = Modifier.fillMaxWidth(),
                minLines = 2,
                maxLines = 3,
                shape = RoundedCornerShape(12.dp)
            )

            // Default toggle
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text("设为默认宠物", style = MaterialTheme.typography.bodyMedium)
                Switch(
                    checked = editState.isDefault,
                    onCheckedChange = { viewModel.updateIsDefault(it) }
                )
            }

            Spacer(modifier = Modifier.height(8.dp))

            // Save button
            Button(
                onClick = { viewModel.savePet() },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(48.dp),
                enabled = !editState.isSaving,
                shape = RoundedCornerShape(12.dp)
            ) {
                if (editState.isSaving) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(24.dp),
                        color = MaterialTheme.colorScheme.onPrimary,
                        strokeWidth = 2.dp
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text("保存中...")
                } else {
                    Text("保存", style = MaterialTheme.typography.titleMedium)
                }
            }

            Spacer(modifier = Modifier.height(32.dp))
        }
    }
}

@Composable
private fun PetTypeSelector(
    selectedType: String,
    onTypeSelected: (String) -> Unit
) {
    val petTypes = listOf(
        "dog" to "狗",
        "cat" to "猫",
        "bird" to "鸟",
        "rabbit" to "兔子",
        "hamster" to "仓鼠",
        "fish" to "鱼",
        "turtle" to "乌龟",
        "other" to "其他"
    )

    Row(
        modifier = Modifier
            .fillMaxWidth()
            .horizontalScroll(rememberScrollState()),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        petTypes.forEach { (value, label) ->
            FilterChip(
                selected = selectedType == value,
                onClick = { onTypeSelected(value) },
                label = { Text(label) }
            )
        }
    }
}
