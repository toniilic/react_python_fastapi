import { loadStripe, Stripe } from '@stripe/stripe-js';

let stripePromise: Promise<Stripe | null> | null = null;

export const getStripe = (): Promise<Stripe | null> => {
  if (!stripePromise) {
    const pk = import.meta.env.VITE_STRIPE_PK as string | undefined;
    if (!pk) {
      console.warn('Stripe publishable key (VITE_STRIPE_PK) is not configured.');
      return Promise.resolve(null);
    }
    stripePromise = loadStripe(pk);
  }
  return stripePromise;
};
