import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getHistoryDetail, getAudioUrl } from '../api';
import AudioPlayer from '../components/AudioPlayer';
import AnalysisResultCard from '../components/AnalysisResultCard';
import FeedbackPanel from '../components/FeedbackPanel';

export default function HistoryDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const data = await getHistoryDetail(id);
        setDetail(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    })();
  }, [id]);

  if (loading) {
    return (
      <div className="text-center py-16">
        <div className="animate-spin w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full mx-auto" />
        <p className="text-gray-400 mt-3 text-sm">加载中...</p>
      </div>
    );
  }

  if (error || !detail) {
    return (
      <div className="text-center py-16">
        <p className="text-red-500">{error || '未找到该记录'}</p>
        <button
          onClick={() => navigate('/history')}
          className="mt-3 text-indigo-600 text-sm underline"
        >
          返回历史记录
        </button>
      </div>
    );
  }

  const formatTime = (ts) => {
    if (!ts) return '';
    return new Date(ts).toLocaleString('zh-CN');
  };

  const analysisResult = detail.analysis_result || detail;

  return (
    <div className="space-y-5">
      {/* Back button */}
      <button
        onClick={() => navigate('/history')}
        className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 transition-colors"
      >
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
        </svg>
        返回历史记录
      </button>

      {/* Audio */}
      {detail.audio_id && (
        <AudioPlayer src={getAudioUrl(detail.audio_id)} label="录音回放" />
      )}

      {/* Info */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-4">
        <div className="grid grid-cols-2 gap-3 text-sm">
          {detail.pet_name && (
            <div>
              <span className="text-gray-400">宠物：</span>
              <span className="text-gray-700">{detail.pet_name}</span>
            </div>
          )}
          {detail.created_at && (
            <div>
              <span className="text-gray-400">时间：</span>
              <span className="text-gray-700">{formatTime(detail.created_at)}</span>
            </div>
          )}
          {detail.duration != null && (
            <div>
              <span className="text-gray-400">时长：</span>
              <span className="text-gray-700">{detail.duration}秒</span>
            </div>
          )}
          {detail.audio_quality && (
            <div>
              <span className="text-gray-400">音质：</span>
              <span className="text-gray-700">{detail.audio_quality}</span>
            </div>
          )}
        </div>
      </div>

      {/* Analysis Result */}
      <AnalysisResultCard result={analysisResult} />

      {/* Feedback */}
      <FeedbackPanel
        analysisResultId={analysisResult.id}
        disabled={!!detail.feedback_type}
      />
    </div>
  );
}
