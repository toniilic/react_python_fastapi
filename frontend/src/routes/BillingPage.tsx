import React, { useEffect, useState } from 'react';
import { Link, Route, Routes, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { PlanList, Plan } from '../components/PlanList';
import { getStripe } from '../lib/stripe';

interface SubscriptionResponse {
  id: number;
  status: string;
  plan_id: string;
}

const BillingHome: React.FC = () => {
  const [plans, setPlans] = useState<Plan[]>([]);
  const [subscriptions, setSubscriptions] = useState<SubscriptionResponse[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const load = async () => {
      const [plansResp, subsResp] = await Promise.all([
        axios.get<Plan[]>('/billing/plans'),
        axios.get<SubscriptionResponse[]>('/billing/subscriptions/me'),
      ]);
      setPlans(plansResp.data);
      setSubscriptions(subsResp.data);
    };
    load().catch((err) => {
      console.error(err);
      setError('Failed to load billing data');
    });
  }, []);

  const handleSubscribe = async (priceId: string) => {
    setError(null);
    setLoading(true);
    try {
      const resp = await axios.post<{ session_id: string }>('/billing/create-checkout-session', {
        price_id: priceId,
      });
      const stripe = await getStripe();
      if (!stripe) return;
      await stripe.redirectToCheckout({ sessionId: resp.data.session_id });
    } catch (err) {
      console.error(err);
      setError('Unable to start checkout, please try again.');
    } finally {
      setLoading(false);
    }
  };

  const active = subscriptions.find((s) => s.status === 'active');

  return (
    <div className="card">
      <h1>Billing</h1>
      {active ? (
        <p className="muted">
          Current plan: <strong>{active.plan_id}</strong> ({active.status})
        </p>
      ) : (
        <p className="muted">No active subscription. Choose a plan below.</p>
      )}
      {error && <div className="error">{error}</div>}
      {loading && <p className="muted">Redirecting to Stripe Checkout…</p>}
      <PlanList plans={plans} onSubscribe={handleSubscribe} />
    </div>
  );
};

const BillingSuccess: React.FC = () => {
  const navigate = useNavigate();
  return (
    <div className="card">
      <h1>Payment successful</h1>
      <p className="muted">Your subscription is being activated. You can now return to the dashboard.</p>
      <button className="button" type="button" onClick={() => navigate('/dashboard')}>
        Go to dashboard
      </button>
    </div>
  );
};

const BillingCancelled: React.FC = () => (
  <div className="card">
    <h1>Checkout cancelled</h1>
    <p className="muted">
      Your payment was not completed. You can restart the flow from the <Link to="/billing">billing page</Link>.
    </p>
  </div>
);

export const BillingPage: React.FC = () => {
  return (
    <Routes>
      <Route index element={<BillingHome />} />
      <Route path="success" element={<BillingSuccess />} />
      <Route path="cancelled" element={<BillingCancelled />} />
    </Routes>
  );
};
