import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

function PetriNetList({ petriNets, onCreateNew }) {
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newNetName, setNewNetName] = useState('');
  const [isCreating, setIsCreating] = useState(false);
  const navigate = useNavigate();

  const handleCreateNew = async (e) => {
    e.preventDefault();
    if (!newNetName.trim()) return;
    
    setIsCreating(true);
    try {
      const newNet = await onCreateNew(newNetName);
      navigate(`/net/${newNet.id}`);
    } catch (error) {
      console.error('Error creating new Petri net:', error);
      alert('Не вдалося створити нову мережу Петрі');
    } finally {
      setIsCreating(false);
      setShowCreateForm(false);
      setNewNetName('');
    }
  };

  return (
    <div className="petri-net-list">
      <div className="header-actions">
        <h2>Мої мережі Петрі</h2>
        <button 
          className="btn btn-primary" 
          onClick={() => setShowCreateForm(!showCreateForm)}
        >
          {showCreateForm ? 'Скасувати' : 'Створити нову'}
        </button>
      </div>

      {showCreateForm && (
        <div className="card">
          <h3>Створити нову мережу Петрі</h3>
          <form onSubmit={handleCreateNew}>
            <div className="form-group">
              <input
                type="text"
                className="form-control"
                value={newNetName}
                onChange={(e) => setNewNetName(e.target.value)}
                placeholder="Назва мережі"
                required
              />
            </div>
            <button 
              type="submit" 
              className="btn btn-primary"
              disabled={isCreating}
            >
              {isCreating ? 'Створення...' : 'Створити'}
            </button>
          </form>
        </div>
      )}

      {petriNets.length === 0 ? (
        <div className="card">
          <p>У вас ще немає жодної мережі Петрі. Створіть нову, натиснувши кнопку вище.</p>
        </div>
      ) : (
        <div className="nets-grid">
          {petriNets.map((net) => (
            <div key={net.id} className="card net-card" onClick={() => navigate(`/net/${net.id}`)}>
              <h3>{net.name}</h3>
              <p>Створено: {new Date(net.created_at).toLocaleDateString()}</p>
              <p>Оновлено: {new Date(net.updated_at).toLocaleDateString()}</p>
              <div className="net-stats">
                <span>Місць: {net.places?.length || 0}</span>
                <span>Переходів: {net.transitions?.length || 0}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default PetriNetList;
