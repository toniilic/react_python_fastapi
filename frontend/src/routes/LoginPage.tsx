import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { AuthForm } from '../components/AuthForm';
import { useAuth } from '../context/AuthContext';

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleLogin = async (email: string, password: string) => {
    const response = await axios.post('/auth/login', { email, password });
    const token = response.data.access_token as string;
    login(token);
    navigate('/dashboard');
  };

  return (
    <>
      <AuthForm title="Sign in" submitLabel="Sign in" onSubmit={handleLogin} />
      <div className="card" style={{ marginTop: '1rem' }}>
        <p className="muted">
          Don&apos;t have an account? <Link to="/register">Create one</Link>.
        </p>
      </div>
    </>
  );
};
