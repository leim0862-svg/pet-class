import { useState } from 'react';
import { submitFeedback } from '../api';

const SPECIES_OPTIONS = [
  { value: 'cat', label: '猫' },
  { value: 'dog', label: '狗' },
  { value: 'unknown', label: '未知' },
];

const SOUND_TYPE_MAP = {
  cat: ['meow', 'purr', 'hiss', 'growl', 'yowl', 'chirp', 'other'],
  dog: ['bark', 'whine', 'growl', 'howl', 'yelp', 'pant', 'other'],
  unknown: ['other'],
};

const INTENT_OPTIONS = [
  { value: 'hungry', label: '饥饿' },
  { value: 'alert', label: '警觉' },
  { value: 'attention_seeking', label: '求关注' },
  { value: 'happy', label: '开心' },
  { value: 'anxious', label: '焦虑' },
  { value: 'aggressive', label: '攻击性' },
  { value: 'pain', label: '疼痛' },
  { value: 'territorial', label: '领地行为' },
  { value: 'greeting', label: '打招呼' },
  { value: 'other', label: '其他' },
];

export default function FeedbackPanel({ analysisResultId, disabled }) {
  const [feedbackType, setFeedbackType] = useState(null);
  const [showCorrection, setShowCorrection] = useState(false);
  const [correctedSpecies, setCorrectedSpecies] = useState('');
  const [correctedSoundType, setCorrectedSoundType] = useState('');
  const [correctedIntent, setCorrectedIntent] = useState('');
  const [comment, setComment] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState(null);

  if (!analysisResultId) return null;

  const handleFeedbackType = (type) => {
    if (disabled || submitted) return;
    setFeedbackType(type);
    setError(null);

    if (type === 'accurate' || type === 'uncertain') {
      doSubmit({ feedback_type: type });
    } else if (type === 'inaccurate') {
      setShowCorrection(true);
    }
  };

  const doSubmit = async (data) => {
    setSubmitting(true);
    setError(null);
    try {
      await submitFeedback({
        analysis_result_id: analysisResultId,
        ...data,
      });
      setSubmitted(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleCorrectionSubmit = () => {
    if (submitting) return;
    doSubmit({
      feedback_type: 'inaccurate',
      corrected_species: correctedSpecies || undefined,
      corrected_sound_type: correctedSoundType || undefined,
      corrected_intent: correctedIntent || undefined,
      comment: comment || undefined,
    });
  };

  const soundTypes = SOUND_TYPE_MAP[correctedSpecies] || SOUND_TYPE_MAP.unknown;

  if (submitted) {
    return (
      <div className="bg-green-50 border border-green-200 rounded-xl p-4 text-center">
        <span className="text-green-600 text-lg mr-2">✓</span>
        <span className="text-green-700 font-medium">反馈已记录，感谢您的帮助！</span>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5 space-y-4">
      <h4 className="text-sm font-semibold text-gray-700">这次分析准确吗？</h4>

      <div className="flex gap-3">
        {[
          { type: 'accurate', label: '准确', icon: '👍', color: 'green' },
          { type: 'inaccurate', label: '不准确', icon: '👎', color: 'red' },
          { type: 'uncertain', label: '不确定', icon: '🤔', color: 'yellow' },
        ].map(({ type, label, icon }) => (
          <button
            key={type}
            onClick={() => handleFeedbackType(type)}
            disabled={disabled || submitting}
            className={`flex-1 py-2.5 px-3 rounded-lg border text-sm font-medium transition-colors ${
              feedbackType === type
                ? 'border-indigo-300 bg-indigo-50 text-indigo-700'
                : 'border-gray-200 bg-gray-50 text-gray-600 hover:bg-gray-100'
            } disabled:opacity-50`}
          >
            <span className="mr-1">{icon}</span>
            {label}
          </button>
        ))}
      </div>

      {showCorrection && !submitted && (
        <div className="space-y-3 pt-3 border-t border-gray-100">
          <p className="text-sm text-gray-500">请提供更正信息：</p>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">物种</label>
            <select
              value={correctedSpecies}
              onChange={(e) => {
                setCorrectedSpecies(e.target.value);
                setCorrectedSoundType('');
              }}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"
            >
              <option value="">请选择</option>
              {SPECIES_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">声音类型</label>
            <select
              value={correctedSoundType}
              onChange={(e) => setCorrectedSoundType(e.target.value)}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"
            >
              <option value="">请选择</option>
              {soundTypes.map((st) => (
                <option key={st} value={st}>
                  {st}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">意图</label>
            <select
              value={correctedIntent}
              onChange={(e) => setCorrectedIntent(e.target.value)}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"
            >
              <option value="">请选择</option>
              {INTENT_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">补充说明</label>
            <textarea
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              rows={2}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 resize-none"
              placeholder="其他想说的..."
            />
          </div>

          <button
            onClick={handleCorrectionSubmit}
            disabled={submitting}
            className="w-full py-2.5 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 transition-colors"
          >
            {submitting ? '提交中...' : '提交反馈'}
          </button>
        </div>
      )}

      {error && <p className="text-red-500 text-sm">{error}</p>}
    </div>
  );
}
