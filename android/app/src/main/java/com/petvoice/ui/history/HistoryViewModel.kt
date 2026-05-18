package com.petvoice.ui.history

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.petvoice.core.network.ApiClient
import com.petvoice.data.model.dto.HistoryDetailDto
import com.petvoice.data.model.dto.HistoryItemDto
import com.petvoice.data.model.dto.toAnalysisResult
import com.petvoice.data.repository.FeedbackRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class HistoryListUiState(
    val items: List<HistoryItemDto> = emptyList(),
    val total: Int = 0,
    val isLoading: Boolean = false,
    val isLoadingMore: Boolean = false,
    val errorMessage: String? = null,
    val hasMore: Boolean = true
)

data class HistoryDetailUiState(
    val detail: HistoryDetailDto? = null,
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val isPlayingAudio: Boolean = false,
    val feedbackSubmitted: Boolean = false
)

class HistoryViewModel(application: Application) : AndroidViewModel(application) {

    private val apiService get() = ApiClient.createApiService()
    private val feedbackRepository = FeedbackRepository()

    private val _listState = MutableStateFlow(HistoryListUiState())
    val listState: StateFlow<HistoryListUiState> = _listState.asStateFlow()

    private val _detailState = MutableStateFlow(HistoryDetailUiState())
    val detailState: StateFlow<HistoryDetailUiState> = _detailState.asStateFlow()

    private var currentPage = 0
    private val pageSize = 20

    fun loadHistory(refresh: Boolean = false) {
        if (refresh) {
            currentPage = 0
            _listState.value = _listState.value.copy(items = emptyList(), hasMore = true)
        }

        if (_listState.value.isLoadingMore) return

        viewModelScope.launch {
            _listState.value = if (currentPage == 0) {
                _listState.value.copy(isLoading = true, errorMessage = null)
            } else {
                _listState.value.copy(isLoadingMore = true)
            }

            try {
                val response = apiService.getHistory(
                    petId = null,
                    limit = pageSize,
                    offset = currentPage * pageSize
                )
                val currentItems = _listState.value.items
                val newItems = if (refresh) response.items else currentItems + response.items
                _listState.value = _listState.value.copy(
                    items = newItems,
                    total = response.total,
                    isLoading = false,
                    isLoadingMore = false,
                    hasMore = newItems.size < response.total
                )
                currentPage++
            } catch (e: Exception) {
                _listState.value = _listState.value.copy(
                    isLoading = false,
                    isLoadingMore = false,
                    errorMessage = "加载历史记录失败: ${e.message}"
                )
            }
        }
    }

    fun loadHistoryDetail(id: Long) {
        viewModelScope.launch {
            _detailState.value = HistoryDetailUiState(isLoading = true)
            try {
                val detail = apiService.getHistoryDetail(id)
                _detailState.value = HistoryDetailUiState(detail = detail, isLoading = false)
            } catch (e: Exception) {
                _detailState.value = HistoryDetailUiState(
                    errorMessage = "加载详情失败: ${e.message}"
                )
            }
        }
    }

    fun submitFeedback(
        analysisResultId: String,
        feedbackType: String,
        comment: String?
    ) {
        viewModelScope.launch {
            feedbackRepository.submitFeedback(
                analysisResultId = analysisResultId,
                feedbackType = feedbackType,
                comment = comment
            ).onSuccess {
                _detailState.value = _detailState.value.copy(feedbackSubmitted = true)
            }
        }
    }

    fun clearListError() {
        _listState.value = _listState.value.copy(errorMessage = null)
    }

    fun clearDetailError() {
        _detailState.value = _detailState.value.copy(errorMessage = null)
    }
}
