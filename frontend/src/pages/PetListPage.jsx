import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getPets, deletePet } from '../api';

export default function PetListPage() {
  const [pets, setPets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadPets = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getPets();
      setPets(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPets();
  }, []);

  const handleDelete = async (id, name) => {
    if (!window.confirm(`确定删除「${name}」的档案吗？`)) return;
    try {
      await deletePet(id);
      setPets((prev) => prev.filter((p) => p.id !== id));
    } catch (err) {
      alert('删除失败：' + err.message);
    }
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
        <button onClick={loadPets} className="mt-3 text-indigo-600 text-sm underline">
          重试
        </button>
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-bold text-gray-800">宠物档案</h1>
        <Link
          to="/pets/new"
          className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 transition-colors"
        >
          + 新增宠物
        </Link>
      </div>

      {pets.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-xl border border-gray-200">
          <span className="text-4xl">🐾</span>
          <p className="text-gray-500 mt-4 text-sm">
            还没有宠物档案。创建档案后，系统可以结合宠物类型和性格生成更贴近的解释。
          </p>
          <Link
            to="/pets/new"
            className="inline-block mt-4 px-5 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 transition-colors"
          >
            创建第一个档案
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {pets.map((pet) => (
            <div
              key={pet.id}
              className="bg-white rounded-xl shadow-sm border border-gray-200 p-5 hover:shadow-md transition-shadow"
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                  <span className="text-3xl">
                    {pet.type === 'cat' ? '🐱' : '🐶'}
                  </span>
                  <div>
                    <h3 className="font-semibold text-gray-800">{pet.name}</h3>
                    <p className="text-sm text-gray-500">
                      {pet.type === 'cat' ? '猫' : '狗'}
                      {pet.breed ? ` · ${pet.breed}` : ''}
                    </p>
                  </div>
                </div>
              </div>

              {pet.personality_tags && pet.personality_tags.length > 0 && (
                <div className="flex flex-wrap gap-1.5 mt-3">
                  {pet.personality_tags.map((tag) => (
                    <span
                      key={tag}
                      className="px-2 py-0.5 bg-indigo-50 text-indigo-600 text-xs rounded-full"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              )}

              <div className="flex gap-2 mt-4 pt-3 border-t border-gray-100">
                <Link
                  to={`/pets/${pet.id}/edit`}
                  className="flex-1 py-1.5 text-center bg-gray-50 text-gray-600 rounded-lg text-sm hover:bg-gray-100 transition-colors"
                >
                  编辑
                </Link>
                <button
                  type="button"
                  onClick={() => handleDelete(pet.id, pet.name)}
                  className="flex-1 py-1.5 text-center bg-red-50 text-red-600 rounded-lg text-sm hover:bg-red-100 transition-colors"
                >
                  删除
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
