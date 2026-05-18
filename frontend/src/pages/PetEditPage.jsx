import { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { createPet, updatePet, getPets } from '../api';

const PERSONALITY_OPTIONS = [
  '胆小', '粘人', '活泼', '警惕', '温顺', '好动', '安静', '攻击性',
];

const emptyForm = {
  name: '',
  type: 'cat',
  breed: '',
  age: '',
  gender: 'unknown',
  personality_tags: [],
  common_behaviors: '',
  is_default: false,
};

export default function PetEditPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const isEdit = Boolean(id);

  const [form, setForm] = useState(emptyForm);
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [loading, setLoading] = useState(isEdit);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (isEdit) {
      (async () => {
        try {
          const pets = await getPets();
          const pet = pets.find((p) => p.id === id);
          if (pet) {
            setForm({
              name: pet.name || '',
              type: pet.type || 'cat',
              breed: pet.breed || '',
              age: pet.age || '',
              gender: pet.gender || 'unknown',
              personality_tags: pet.personality_tags || [],
              common_behaviors: pet.common_behaviors || '',
              is_default: pet.is_default || false,
            });
          } else {
            setError('未找到该宠物');
          }
        } catch (err) {
          setError(err.message);
        } finally {
          setLoading(false);
        }
      })();
    }
  }, [id, isEdit]);

  const handleChange = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors((prev) => {
        const next = { ...prev };
        delete next[field];
        return next;
      });
    }
  };

  const toggleTag = (tag) => {
    setForm((prev) => ({
      ...prev,
      personality_tags: prev.personality_tags.includes(tag)
        ? prev.personality_tags.filter((t) => t !== tag)
        : [...prev.personality_tags, tag],
    }));
  };

  const validate = () => {
    const errs = {};
    if (!form.name.trim()) {
      errs.name = '请输入宠物名称';
    } else if (form.name.length > 30) {
      errs.name = '名称不能超过30个字符';
    }
    setErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setSubmitting(true);
    setError(null);

    const payload = {
      name: form.name.trim(),
      type: form.type,
      breed: form.breed.trim() || undefined,
      age: form.age.trim() || undefined,
      gender: form.gender,
      personality_tags: form.personality_tags,
      common_behaviors: form.common_behaviors.trim() || undefined,
      is_default: form.is_default,
    };

    try {
      if (isEdit) {
        await updatePet(id, payload);
      } else {
        await createPet(payload);
      }
      navigate('/pets');
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-16">
        <div className="animate-spin w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full mx-auto" />
      </div>
    );
  }

  return (
    <div className="max-w-lg mx-auto">
      <h1 className="text-xl font-bold text-gray-800 mb-6">
        {isEdit ? '编辑宠物档案' : '新增宠物'}
      </h1>

      <form onSubmit={handleSubmit} className="space-y-5 bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        {/* Name */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            宠物名称 <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            value={form.name}
            onChange={(e) => handleChange('name', e.target.value)}
            maxLength={30}
            className={`w-full border rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 ${
              errors.name ? 'border-red-300' : 'border-gray-300'
            }`}
            placeholder="给宠物起个名字"
          />
          {errors.name && <p className="text-red-500 text-xs mt-1">{errors.name}</p>}
        </div>

        {/* Type */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">宠物类型</label>
          <div className="flex gap-3">
            {[
              { value: 'cat', label: '🐱 猫' },
              { value: 'dog', label: '🐶 狗' },
            ].map((opt) => (
              <button
                key={opt.value}
                type="button"
                onClick={() => handleChange('type', opt.value)}
                className={`flex-1 py-2.5 rounded-lg border text-sm font-medium transition-colors ${
                  form.type === opt.value
                    ? 'border-indigo-300 bg-indigo-50 text-indigo-700'
                    : 'border-gray-200 bg-gray-50 text-gray-600 hover:bg-gray-100'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        {/* Breed */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">品种</label>
          <input
            type="text"
            value={form.breed}
            onChange={(e) => handleChange('breed', e.target.value)}
            className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"
            placeholder="例如：英短、金毛"
          />
        </div>

        {/* Age */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">年龄</label>
          <input
            type="text"
            value={form.age}
            onChange={(e) => handleChange('age', e.target.value)}
            className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"
            placeholder="例如：3岁"
          />
        </div>

        {/* Gender */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">性别</label>
          <div className="flex gap-3">
            {[
              { value: 'male', label: '公' },
              { value: 'female', label: '母' },
              { value: 'unknown', label: '未知' },
            ].map((opt) => (
              <button
                key={opt.value}
                type="button"
                onClick={() => handleChange('gender', opt.value)}
                className={`flex-1 py-2.5 rounded-lg border text-sm font-medium transition-colors ${
                  form.gender === opt.value
                    ? 'border-indigo-300 bg-indigo-50 text-indigo-700'
                    : 'border-gray-200 bg-gray-50 text-gray-600 hover:bg-gray-100'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        {/* Personality tags */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">性格标签</label>
          <div className="flex flex-wrap gap-2">
            {PERSONALITY_OPTIONS.map((tag) => (
              <button
                key={tag}
                type="button"
                onClick={() => toggleTag(tag)}
                className={`px-3 py-1.5 rounded-full text-xs font-medium transition-colors ${
                  form.personality_tags.includes(tag)
                    ? 'bg-indigo-100 text-indigo-700 border border-indigo-200'
                    : 'bg-gray-50 text-gray-500 border border-gray-200 hover:bg-gray-100'
                }`}
              >
                {tag}
              </button>
            ))}
          </div>
        </div>

        {/* Common behaviors */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">常见行为</label>
          <textarea
            value={form.common_behaviors}
            onChange={(e) => handleChange('common_behaviors', e.target.value)}
            rows={3}
            className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 resize-none"
            placeholder="描述宠物的常见行为习惯..."
          />
        </div>

        {/* Default pet */}
        <div className="flex items-center gap-2">
          <input
            type="checkbox"
            id="is_default"
            checked={form.is_default}
            onChange={(e) => handleChange('is_default', e.target.checked)}
            className="w-4 h-4 text-indigo-600 border-gray-300 rounded focus:ring-indigo-500"
          />
          <label htmlFor="is_default" className="text-sm text-gray-700">
            设为默认宠物
          </label>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-3">
            <p className="text-red-600 text-sm">{error}</p>
          </div>
        )}

        {/* Buttons */}
        <div className="flex gap-3 pt-2">
          <button
            type="submit"
            disabled={submitting}
            className="flex-1 py-2.5 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 transition-colors"
          >
            {submitting ? '保存中...' : isEdit ? '保存修改' : '创建宠物'}
          </button>
          <button
            type="button"
            onClick={() => navigate('/pets')}
            className="px-5 py-2.5 bg-gray-100 text-gray-600 rounded-lg text-sm font-medium hover:bg-gray-200 transition-colors"
          >
            取消
          </button>
        </div>
      </form>
    </div>
  );
}
