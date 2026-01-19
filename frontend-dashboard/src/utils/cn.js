import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

/**
 * Utility for merging Tailwind CSS classes
 * Handles conflicting classes intelligently
 */
export function cn(...inputs) {
  return twMerge(clsx(inputs));
}
