import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import InstantTranslatePage from './pages/InstantTranslatePage';
import PetListPage from './pages/PetListPage';
import PetEditPage from './pages/PetEditPage';
import HistoryListPage from './pages/HistoryListPage';
import HistoryDetailPage from './pages/HistoryDetailPage';

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<InstantTranslatePage />} />
          <Route path="/pets" element={<PetListPage />} />
          <Route path="/pets/new" element={<PetEditPage />} />
          <Route path="/pets/:id/edit" element={<PetEditPage />} />
          <Route path="/history" element={<HistoryListPage />} />
          <Route path="/history/:id" element={<HistoryDetailPage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}

export default App;
