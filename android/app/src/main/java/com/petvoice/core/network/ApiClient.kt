package com.petvoice.core.network

import com.petvoice.core.config.AppConfig
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object ApiClient {

    private var baseUrl = AppConfig.DEFAULT_BASE_URL

    private val okHttpClient: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)
            .readTimeout(60, TimeUnit.SECONDS)
            .writeTimeout(60, TimeUnit.SECONDS)
            .addInterceptor(HttpLoggingInterceptor().apply {
                level = HttpLoggingInterceptor.Level.BODY
            })
            .build()
    }

    private val retrofit: Retrofit by lazy {
        buildRetrofit()
    }

    private fun buildRetrofit(): Retrofit {
        return Retrofit.Builder()
            .baseUrl(ensureTrailingSlash(baseUrl))
            .client(okHttpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
    }

    private var cachedService: ApiService? = null

    fun createApiService(): ApiService {
        if (cachedService == null) {
            cachedService = retrofit.create(ApiService::class.java)
        }
        return cachedService!!
    }

    fun setBaseUrl(url: String) {
        val normalized = ensureTrailingSlash(url)
        if (normalized != ensureTrailingSlash(baseUrl)) {
            baseUrl = url
            cachedService = null
        }
    }

    fun getBaseUrl(): String = baseUrl

    private fun ensureTrailingSlash(url: String): String {
        return if (url.endsWith("/")) url else "$url/"
    }

    fun resetService() {
        cachedService = null
    }
}
