export default function PetSelector({ pets, selectedPet, onSelectPet }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-2">选择宠物（可选）</label>
      <select
        value={selectedPet?.id || ''}
        onChange={(e) => {
          const pet = pets.find((p) => p.id === e.target.value) || null;
          onSelectPet(pet);
        }}
        className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white"
      >
        <option value="">不选择宠物</option>
        {pets.map((pet) => (
          <option key={pet.id} value={pet.id}>
            {pet.type === 'cat' ? '🐱' : '🐶'} {pet.name} {pet.breed ? `(${pet.breed})` : ''}
          </option>
        ))}
      </select>
    </div>
  );
}
