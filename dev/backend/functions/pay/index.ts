import { createClient } from "npm:@supabase/supabase-js@2";
import { makeHandler } from "./core.js";

const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false, autoRefreshToken: false },
});
const handle = makeHandler({ db, env: (k: string) => Deno.env.get(k) ?? "", fetchFn: fetch });
Deno.serve(handle);
