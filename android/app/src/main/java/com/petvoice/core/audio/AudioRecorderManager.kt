package com.petvoice.core.audio

import android.content.Context
import android.media.MediaRecorder
import java.io.File
import java.util.UUID

class AudioRecorderManager(private val context: Context) {

    private var recorder: MediaRecorder? = null
    private var currentFile: File? = null
    private var startTime: Long = 0

    fun startRecording(): File {
        val outputFile = createAudioFile()
        currentFile = outputFile
        startTime = System.currentTimeMillis()

        recorder = MediaRecorder().apply {
            setAudioSource(MediaRecorder.AudioSource.MIC)
            setOutputFormat(MediaRecorder.OutputFormat.MPEG_4)
            setAudioEncoder(MediaRecorder.AudioEncoder.AAC)
            setAudioChannels(1)
            setAudioSamplingRate(44100)
            setAudioEncodingBitRate(128000)
            setOutputFile(outputFile.absolutePath)
            prepare()
            start()
        }
        return outputFile
    }

    fun stopRecording(): File? {
        return try {
            recorder?.apply {
                stop()
                release()
            }
            recorder = null
            val duration = getRecordingDurationSeconds()
            // If recording was too short, delete the file
            if (duration < 1) {
                currentFile?.delete()
                currentFile = null
                null
            } else {
                currentFile
            }
        } catch (e: RuntimeException) {
            recorder?.release()
            recorder = null
            currentFile?.delete()
            currentFile = null
            null
        }
    }

    fun cancelRecording() {
        try {
            recorder?.release()
        } catch (_: Exception) {
        }
        recorder = null
        currentFile?.delete()
        currentFile = null
        startTime = 0
    }

    fun getRecordingDurationSeconds(): Int {
        return if (startTime > 0) {
            ((System.currentTimeMillis() - startTime) / 1000).toInt()
        } else 0
    }

    fun isRecording(): Boolean = recorder != null

    private fun createAudioFile(): File {
        val dir = File(context.cacheDir, "recordings")
        if (!dir.exists()) dir.mkdirs()
        return File(dir, "${UUID.randomUUID()}.m4a")
    }
}
