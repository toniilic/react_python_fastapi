import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

interface UserResponse {
  id: number;
  email: string;
  is_active: boolean;
}

interface SubscriptionResponse {
  id: number;
  status: string;
  plan_id: string;
}

export const DashboardPage: React.FC = () => {
  const { logout } = useAuth();
  const [user, setUser] = useState<UserResponse | null>(null);
  const [subscriptions, setSubscriptions] = useState<SubscriptionResponse[]>([]);

  useEffect(() => {
    const load = async () => {
      const [meResp, subsResp] = await Promise.all([
        axios.get<UserResponse>('/users/me'),
        axios.get<SubscriptionResponse[]>('/billing/subscriptions/me'),
      ]);
      setUser(meResp.data);
      setSubscriptions(subsResp.data);
    };
    load().catch((err) => {
      console.error(err);
    });
  }, []);

  const activeSub = subscriptions.find((s) => s.status === 'active');

  return (
    <div className="card">
      <h1>Dashboard</h1>
      {user ? (
        <>
          <p>
            Signed in as <strong>{user.email}</strong>
          </p>
          <p className="muted">
            Subscription status:{' '}
            {activeSub ? (
              <>
                <strong>{activeSub.plan_id}</strong> ({activeSub.status})
              </>
            ) : (
              'no active subscription'
            )}
          </p>
          <button className="button secondary" type="button" onClick={logout}>
            Sign out
          </button>
        </>
      ) : (
        <p>Loading…</p>
      )}
    </div>
  );
};
