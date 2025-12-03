import React from 'react';

export interface Plan {
  id: string;
  name: string;
  price_id: string;
  currency: string;
  amount: number;
}

interface PlanListProps {
  plans: Plan[];
  onSubscribe: (priceId: string) => void;
}

export const PlanList: React.FC<PlanListProps> = ({ plans, onSubscribe }) => {
  if (!plans.length) {
    return <p className="muted">No plans are currently available.</p>;
  }

  return (
    <div className="plans">
      {plans.map((plan) => (
        <div key={plan.id} className="plan">
          <h3>{plan.name}</h3>
          <p>
            <strong>
              {(plan.amount / 100).toFixed(2)} {plan.currency.toUpperCase()}/month
            </strong>
          </p>
          <button className="button" type="button" onClick={() => onSubscribe(plan.price_id)}>
            Subscribe
          </button>
        </div>
      ))}
    </div>
  );
};
