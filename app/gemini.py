"""Small wrapper around the optional Google Gemini API. No keys in logs or outputs."""
import os

class AIUnavailable(Exception):
    pass

def model_name():
    return os.getenv('GEMINI_MODEL','').strip() or 'gemini-3.5-flash-lite'

def reason(exc):
    return str(exc) if str(exc) in {'ai_missing','ai_quota','ai_auth','ai_model','ai_format','ai_sdk','ai_network'} else 'ai_error'

def configured():
    return bool(os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY'))

def generate(prompt, instruction, json_mode=False):
    key=os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
    if not key:
        raise AIUnavailable('ai_missing')
    try:
        from google import genai
        from google.genai import types
        with genai.Client(api_key=key, http_options=types.HttpOptions(timeout=25000)) as client:
            response=client.models.generate_content(
                model=model_name(),
                contents=prompt,
                config=types.GenerateContentConfig(system_instruction=instruction,
                    response_mime_type='application/json' if json_mode else 'text/plain',
                    max_output_tokens=3000))
        result=response.text
        if not result or not result.strip():
            raise AIUnavailable('ai_format')
        return result.strip()
    except AIUnavailable:
        raise
    except ImportError:
        raise AIUnavailable('ai_sdk') from None
    except Exception as exc:
        # Some SDK errors contain request details; never expose them to the UI.
        code=str(getattr(exc,'code',''))
        kind={'429':'ai_quota','401':'ai_auth','403':'ai_auth','404':'ai_model'}.get(code,'ai_error')
        if 'API_KEY_INVALID' in str(exc): kind='ai_auth'
        if isinstance(exc, OSError) or type(exc).__name__ in ('ConnectError','ReadTimeout','ConnectTimeout'): kind='ai_network'
        raise AIUnavailable(kind) from None
