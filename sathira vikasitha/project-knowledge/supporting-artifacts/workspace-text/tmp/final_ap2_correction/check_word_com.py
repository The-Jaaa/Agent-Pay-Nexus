try:
    import win32com.client
    print("win32com available")
except Exception as exc:
    print("win32com unavailable", repr(exc))
try:
    import comtypes.client
    print("comtypes available")
except Exception as exc:
    print("comtypes unavailable", repr(exc))
