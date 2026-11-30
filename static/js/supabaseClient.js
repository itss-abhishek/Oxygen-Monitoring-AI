/**
 * static/js/supabaseClient.js — Centralized Supabase Client Configuration
 * 
 * Replace YOUR_SUPABASE_URL and YOUR_SUPABASE_ANON_KEY with your project credentials:
 * Found in Supabase Dashboard > Project Settings > API
 */

const SUPABASE_CONFIG = {
  url: 'https://ujtcplqbfhpexajuyooo.supabase.co',
  anonKey: 'sb_publishable_32T49nhYv7-NYDgSbRkyUQ_ECirtKwu'
};

function isSupabaseConfigured() {
  return Boolean(
    SUPABASE_CONFIG.url &&
    SUPABASE_CONFIG.anonKey &&
    !SUPABASE_CONFIG.url.includes('YOUR_SUPABASE_URL') &&
    !SUPABASE_CONFIG.anonKey.includes('YOUR_SUPABASE_ANON_KEY')
  );
}

let supabaseClient = null;

function initSupabase() {
  if (typeof window.supabase !== 'undefined' && typeof window.supabase.createClient === 'function') {
    if (isSupabaseConfigured()) {
      try {
        supabaseClient = window.supabase.createClient(SUPABASE_CONFIG.url, SUPABASE_CONFIG.anonKey, {
          auth: {
            persistSession: true,
            autoRefreshToken: true,
            detectSessionInUrl: true
          }
        });
      } catch (err) {
        console.error('Supabase initialization failed:', err);
      }
    } else {
      console.info('Supabase: Running in placeholder mode. Update SUPABASE_CONFIG in static/js/supabaseClient.js with your project credentials.');
    }
  } else {
    console.warn('Supabase JS SDK (@supabase/supabase-js) is not yet loaded.');
  }
}

// Auto-initialize when script loads
initSupabase();

// Expose globally for application modules
window.SUPABASE_CONFIG = SUPABASE_CONFIG;
window.isSupabaseConfigured = isSupabaseConfigured;
window.getSupabase = () => supabaseClient;

