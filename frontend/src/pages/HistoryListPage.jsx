import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getHistory } from '../api';

export default function HistoryListPage() {
  const navigate = useNavigate();
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState(null);
  const [offset, setOffset] = useState(0);
  const limit = 20;

  const loadHistory = async (currentOffset = 0, append = false) => {
    if (append) {
      setLoadingMore(true);
    } else {
      setLoading(true);
    }
    setError(null);
    try {
      const data = await getHistory({ limit, offset: currentOffset });
      setItems((prev) => (append ? [...prev, ...data.items] : data.items));
      setTotal(data.total);
      setOffset(currentOffset);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
      setLoadingMore(false);
    }
  };

  useEffect(() => {
    loadHistory(0);
  }, []);

  const loadMore = () => {
    loadHistory(offset + limit, true);
  };

  const formatTime = (ts) => {
    if (!ts) return '';
    const d = new Date(ts);
    return d.toLocaleString('zh-CN', {
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  if (loading) {
    return (
      <div className="text-center py-16">
        <div className="animate-spin w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full mx-auto" />
        <p className="text-gray-400 mt-3 text-sm">加载中...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-16">
        <p className="text-red-500">{error}</p>
        <button onClick={() => loadHistory(0)} className="mt-3 text-indigo-600 text-sm underline">
          重试
        </button>
      </div>
    );
  }

  return (
    <div>
      <h1 className="text-xl font-bold text-gray-800 mb-6">历史记录</h1>

      {items.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-xl border border-gray-200">
          <span className="text-4xl">📋</span>
          <p className="text-gray-500 mt-4 text-sm">暂无分析记录</p>
        </div>
      ) : (
        <>
          <p className="text-sm text-gray-400 mb-4">共 {total} 条记录</p>
          <div className="space-y-3">
            {items.map((item) => (
              <div
                key={item.id}
                onClick={() => navigate(`/history/${item.id}`)}
                className="bg-white rounded-xl shadow-sm border border-gray-200 p-4 hover:shadow-md cursor-pointer transition-shadow"
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-medium text-gray-800 truncate">
                        {item.pet_name || '未知宠物'}
                      </span>
                      {item.sound_type && (
                        <span className="px-2 py-0.5 bg-blue-50 text-blue-600 text-xs rounded-full">
                          {item.sound_type}
                        </span>
                      )}
                      {item.intent_label && (
                        <span className="px-2 py-0.5 bg-green-50 text-green-600 text-xs rounded-full">
                          {item.intent_label}
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-gray-400 mt-1">
                      {formatTime(item.created_at)}
                    </p>
                  </div>
                  <div className="flex items-center gap-3 ml-4">
                    {item.confidence != null && (
                      <span className="text-sm font-semibold text-gray-600">
                        {Math.round(item.confidence * 100)}%
                      </span>
                    )}
                    {item.feedback_type && (
                      <span
                        className={`px-2 py-0.5 text-xs rounded-full ${
                          item.feedback_type === 'positive'
                            ? 'bg-green-50 text-green-600'
                            : item.feedback_type === 'negative'
                              ? 'bg-red-50 text-red-600'
                              : 'bg-yellow-50 text-yellow-600'
                        }`}
                      >
                        {item.feedback_type === 'positive'
                          ? '已反馈:准确'
                          : item.feedback_type === 'negative'
                            ? '已反馈:不准确'
                            : '已反馈:不确定'}
                      </span>
                    )}
                    <svg className="w-4 h-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                    </svg>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {items.length < total && (
            <div className="text-center mt-6">
              <button
                onClick={loadMore}
                disabled={loadingMore}
                className="px-6 py-2 bg-gray-100 text-gray-600 rounded-lg text-sm font-medium hover:bg-gray-200 disabled:opacity-50 transition-colors"
              >
                {loadingMore ? '加载中...' : '加载更多'}
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
