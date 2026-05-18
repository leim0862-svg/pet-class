export default function AudioRecorder({ isRecording, duration, onStart, onStop, error }) {
  return (
    <div className="flex flex-col items-center gap-4">
      <button
        type="button"
        onClick={isRecording ? onStop : onStart}
        className={`relative w-32 h-32 rounded-full flex items-center justify-center transition-all duration-200 focus:outline-none focus:ring-4 ${
          isRecording
            ? 'bg-red-500 hover:bg-red-600 focus:ring-red-300 animate-pulse'
            : 'bg-gray-200 hover:bg-gray-300 focus:ring-indigo-300'
        }`}
        aria-label={isRecording ? '停止录音' : '开始录音'}
      >
        {isRecording ? (
          <div className="w-10 h-10 bg-white rounded-sm" />
        ) : (
          <svg
            className="w-12 h-12 text-red-500"
            fill="currentColor"
            viewBox="0 0 24 24"
          >
            <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z" />
            <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z" />
          </svg>
        )}
      </button>

      <div className="text-center">
        {isRecording ? (
          <>
            <p className="text-red-500 font-medium text-sm">正在录音...</p>
            <p className="text-2xl font-mono text-gray-700 mt-1">
              {String(Math.floor(duration / 60)).padStart(2, '0')}:
              {String(duration % 60).padStart(2, '0')}
            </p>
          </>
        ) : (
          <p className="text-gray-500 text-sm">点击按钮开始录音</p>
        )}
      </div>

      {error && (
        <p className="text-red-500 text-sm bg-red-50 px-4 py-2 rounded-lg">{error}</p>
      )}
    </div>
  );
}
