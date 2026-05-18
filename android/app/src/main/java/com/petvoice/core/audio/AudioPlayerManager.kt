package com.petvoice.core.audio

import android.media.AudioAttributes
import android.media.MediaPlayer
import java.io.File

class AudioPlayerManager {

    private var player: MediaPlayer? = null
    private var isPlaying = false

    fun playFile(file: File, onComplete: (() -> Unit)? = null) {
        stop()
        player = MediaPlayer().apply {
            setAudioAttributes(
                AudioAttributes.Builder()
                    .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .build()
            )
            setDataSource(file.absolutePath)
            setOnCompletionListener {
                isPlaying = false
                onComplete?.invoke()
            }
            setOnErrorListener { _, _, _ ->
                isPlaying = false
                false
            }
            prepare()
            start()
            isPlaying = true
        }
    }

    fun playUrl(url: String, onComplete: (() -> Unit)? = null) {
        stop()
        player = MediaPlayer().apply {
            setAudioAttributes(
                AudioAttributes.Builder()
                    .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .build()
            )
            setDataSource(url)
            setOnCompletionListener {
                isPlaying = false
                onComplete?.invoke()
            }
            setOnErrorListener { _, _, _ ->
                isPlaying = false
                false
            }
            prepareAsync()
            setOnPreparedListener {
                start()
                isPlaying = true
            }
        }
    }

    fun stop() {
        try {
            player?.apply {
                if (isPlaying) {
                    stop()
                }
                release()
            }
        } catch (_: Exception) {
        }
        player = null
        isPlaying = false
    }

    fun getIsPlaying(): Boolean = isPlaying

    fun release() {
        stop()
    }
}
