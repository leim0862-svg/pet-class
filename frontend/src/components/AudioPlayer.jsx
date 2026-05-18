export default function AudioPlayer({ src, label }) {
  if (!src) return null;

  return (
    <div className="bg-gray-50 rounded-xl p-4 border border-gray-200">
      {label && <p className="text-sm text-gray-500 mb-2">{label}</p>}
      <audio controls className="w-full" src={src}>
        您的浏览器不支持音频播放
      </audio>
    </div>
  );
}
