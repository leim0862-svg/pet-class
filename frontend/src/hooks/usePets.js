import { useState, useCallback, useEffect } from 'react';
import { getPets } from '../api';

export function usePets() {
  const [pets, setPets] = useState([]);
  const [selectedPet, setSelectedPet] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const loadPets = useCallback(async () => {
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
  }, []);

  const selectPet = useCallback((pet) => {
    setSelectedPet(pet);
  }, []);

  useEffect(() => {
    loadPets();
  }, [loadPets]);

  return { pets, selectedPet, loading, error, loadPets, selectPet };
}
