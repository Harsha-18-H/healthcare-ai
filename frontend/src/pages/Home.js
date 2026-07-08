import React from 'react';
import { useNavigate } from 'react-router-dom';

function Home() {
  const navigate = useNavigate();

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <h1 style={styles.title}>🏥 Healthcare AI</h1>
        <p style={styles.subtitle}>
          Explainable Multimodal Continuous Learning Framework
          for Personalized Healthcare Prediction
        </p>
        <div style={styles.features}>
          <div style={styles.feature}>🔬 AI Disease Prediction</div>
          <div style={styles.feature}>🧠 SHAP Explainability</div>
          <div style={styles.feature}>💊 GenAI Recommendations</div>
          <div style={styles.feature}>📊 Continuous Learning</div>
        </div>
        <button
          style={styles.button}
          onClick={() => navigate('/predict')}
        >
          Start Prediction →
        </button>
      </div>
    </div>
  );
}

const styles = {
  container: {
    minHeight: '100vh',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontFamily: 'Arial, sans-serif'
  },
  card: {
    background: 'white',
    borderRadius: '20px',
    padding: '50px',
    maxWidth: '600px',
    width: '90%',
    textAlign: 'center',
    boxShadow: '0 20px 60px rgba(0,0,0,0.2)'
  },
  title: {
    fontSize: '2.5rem',
    color: '#333',
    marginBottom: '10px'
  },
  subtitle: {
    color: '#666',
    fontSize: '1rem',
    lineHeight: '1.6',
    marginBottom: '30px'
  },
  features: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '15px',
    marginBottom: '30px'
  },
  feature: {
    background: '#f0f4ff',
    padding: '15px',
    borderRadius: '10px',
    color: '#4a6cf7',
    fontWeight: 'bold',
    fontSize: '0.9rem'
  },
  button: {
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white',
    border: 'none',
    padding: '15px 40px',
    borderRadius: '30px',
    fontSize: '1.1rem',
    cursor: 'pointer',
    fontWeight: 'bold'
  }
};

export default Home;