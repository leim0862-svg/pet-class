const API_BASE = 'http://localhost:8000';

export async function analyzeAudio({ audioBlob, petId, petTypeHint, sceneText }) {
  const formData = new FormData();
  formData.append('file', audioBlob, 'recording.webm');
  if (petId) formData.append('pet_id', petId);
  if (petTypeHint) formData.append('pet_type_hint', petTypeHint);
  if (sceneText) formData.append('scene_text', sceneText);
  const res = await fetch(`${API_BASE}/api/v1/analyze`, { method: 'POST', body: formData });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || '分析失败');
  }
  return res.json();
}

export async function getPets() {
  const res = await fetch(`${API_BASE}/api/v1/pets`);
  if (!res.ok) throw new Error('获取宠物列表失败');
  return res.json();
}

export async function createPet(data) {
  const res = await fetch(`${API_BASE}/api/v1/pets`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || '创建宠物失败');
  }
  return res.json();
}

export async function updatePet(id, data) {
  const res = await fetch(`${API_BASE}/api/v1/pets/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || '更新宠物失败');
  }
  return res.json();
}

export async function deletePet(id) {
  const res = await fetch(`${API_BASE}/api/v1/pets/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error('删除宠物失败');
}

export async function submitFeedback(data) {
  const res = await fetch(`${API_BASE}/api/v1/feedbacks`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || '提交反馈失败');
  }
  return res.json();
}

export async function getHistory(params = {}) {
  const query = new URLSearchParams();
  if (params.petId) query.set('pet_id', params.petId);
  if (params.limit) query.set('limit', params.limit);
  if (params.offset) query.set('offset', params.offset);
  const qs = query.toString();
  const url = `${API_BASE}/api/v1/history${qs ? '?' + qs : ''}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error('获取历史记录失败');
  return res.json();
}

export async function getHistoryDetail(id) {
  const res = await fetch(`${API_BASE}/api/v1/history/${id}`);
  if (!res.ok) throw new Error('获取历史详情失败');
  return res.json();
}

export function getAudioUrl(id) {
  return `${API_BASE}/api/v1/audios/${id}`;
}
