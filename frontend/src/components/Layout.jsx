import { NavLink } from 'react-router-dom';

export default function Layout({ children }) {
  const linkClass = ({ isActive }) =>
    `px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
      isActive
        ? 'bg-indigo-100 text-indigo-700'
        : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
    }`;

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-4xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-2xl">🐾</span>
            <span className="font-bold text-lg text-gray-800">宠物语音翻译器</span>
          </div>
          <div className="flex items-center gap-1">
            <NavLink to="/" className={linkClass} end>
              即时翻译
            </NavLink>
            <NavLink to="/pets" className={linkClass}>
              宠物档案
            </NavLink>
            <NavLink to="/history" className={linkClass}>
              历史记录
            </NavLink>
          </div>
        </div>
      </nav>
      <main className="max-w-4xl mx-auto px-4 py-6">{children}</main>
    </div>
  );
}
