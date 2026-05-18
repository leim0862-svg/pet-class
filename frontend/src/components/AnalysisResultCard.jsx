export default function AnalysisResultCard({ result }) {
  if (!result) return null;

  const confidence = result.confidence ?? 0;
  const confidencePercent = Math.round(confidence * 100);
  const confidenceColor =
    confidencePercent >= 70
      ? 'bg-green-500'
      : confidencePercent >= 40
        ? 'bg-yellow-500'
        : 'bg-red-500';

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
      {/* Summary */}
      <div className="bg-indigo-50 px-6 py-4">
        <p className="text-lg font-semibold text-indigo-900">{result.summary || '分析完成'}</p>
      </div>

      <div className="px-6 py-5 space-y-5">
        {/* Confidence */}
        <div>
          <div className="flex items-center justify-between mb-1">
            <span className="text-sm font-medium text-gray-600">置信度</span>
            <span className="text-sm font-bold text-gray-800">{confidencePercent}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2.5">
            <div
              className={`h-2.5 rounded-full transition-all ${confidenceColor}`}
              style={{ width: `${confidencePercent}%` }}
            />
          </div>
        </div>

        {/* Sound type & Emotion badges */}
        <div className="flex flex-wrap gap-2">
          {result.sound_type && (
            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-700">
              🎵 {result.sound_type}
            </span>
          )}
          {result.emotion && (
            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-purple-100 text-purple-700">
              💭 {result.emotion}
            </span>
          )}
          {result.intent_label && (
            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-700">
              🎯 {result.intent_label}
            </span>
          )}
        </div>

        {/* Possible Meanings */}
        {result.possible_meanings && result.possible_meanings.length > 0 && (
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">可能的含义</h4>
            <ul className="space-y-1">
              {result.possible_meanings.map((meaning, i) => (
                <li key={i} className="flex items-start gap-2 text-sm text-gray-600">
                  <span className="text-indigo-400 mt-0.5 shrink-0">•</span>
                  {meaning}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Suggestions */}
        {result.suggestions && result.suggestions.length > 0 && (
          <div>
            <h4 className="text-sm font-semibold text-gray-700 mb-2">建议</h4>
            <ul className="space-y-1">
              {result.suggestions.map((suggestion, i) => (
                <li key={i} className="flex items-start gap-2 text-sm text-gray-600">
                  <span className="text-green-400 mt-0.5 shrink-0">✓</span>
                  {suggestion}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Risk Notice */}
        {result.risk_notice && (
          <div className="bg-amber-50 border border-amber-200 rounded-lg p-4">
            <div className="flex items-start gap-2">
              <span className="text-amber-500 text-lg shrink-0">⚠️</span>
              <div>
                <p className="text-sm font-medium text-amber-800">风险提示</p>
                <p className="text-sm text-amber-700 mt-1">{result.risk_notice}</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
