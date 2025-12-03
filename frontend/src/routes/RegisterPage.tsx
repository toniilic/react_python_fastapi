import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { AuthForm } from '../components/AuthForm';
import { useAuth } from '../context/AuthContext';

export const RegisterPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleRegister = async (email: string, password: string) => {
    await axios.post('/auth/register', { email, password });
    const loginResp = await axios.post('/auth/login', { email, password });
    const token = loginResp.data.access_token as string;
    login(token);
    navigate('/dashboard');
  };

  return (
    <>
      <AuthForm title="Create account" submitLabel="Create account" onSubmit={handleRegister} />
      <div className="card" style={{ marginTop: '1rem' }}>
        <p className="muted">
          Already have an account? <Link to="/login">Sign in</Link>.
        </p>
      </div>
    </>
  );
};
