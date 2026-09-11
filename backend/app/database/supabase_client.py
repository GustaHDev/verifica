import os
from supabase import create_client, Client

_SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
_SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")

if not _SUPABASE_URL or not _SUPABASE_KEY:
    raise ValueError("URL do supabase ou chave de API não encontrada. Verifique as variáveis de ambiente.")

supabase: Client = create_client(
    _SUPABASE_URL,
    _SUPABASE_KEY
)