/* Shared database settings (Supabase). See supabase/README.md.
   Paste your Project URL and the "anon public" key here. Both are safe to publish:
   the database rules in supabase/schema.sql decide what visitors can do.
   NEVER put the "service_role" key here.
   Leave them empty and every site keeps working, with data saved only in each visitor's browser. */
window.GOOD_DB={
  url:'https://rkmnspqtarjpjxxtvqdg.supabase.co',
  key:'sb_publishable_d2tABTtJmdBq1ejXOwhpeQ_s9rhctPu',  // publishable (public) key
  // public push key for donor alerts: open .../functions/v1/donor-alerts to see yours. Leave empty to hide alerts.
  vapid:'BBh_eZWA6ngcJSjaYQOZ-3nMHMsFbXPPFDunSD0kqXGPiKnA8ZJbdVhbYpYlJmIuH_nYPja4FpjNxBRiK8WkysI'
};
