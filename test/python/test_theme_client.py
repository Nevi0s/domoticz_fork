"""Run python test/python/test_theme_client.py ./domoticz with Playwright and Chromium.

The browser contexts share only a temporary Domoticz instance. No existing
installation, account or browser profile is used.
"""
import base64
import json
import secrets
import shutil
import sys
from pathlib import Path


def main(executable):
    from playwright.sync_api import sync_playwright
    import test_calibration as lab

    root = Path(__file__).resolve().parents[2]
    with lab.start_domoticz(str(Path(executable).absolute()), str(root), None) as server, sync_playwright() as pw:
        base = f"http://127.0.0.1:{server.port}"
        api = base + "/json.htm?type=command&param="
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))

        def login(name, password):
            page = browser.new_page()
            response = page.request.post(api + "logincheck", form={
                "username": base64.b64encode(name.encode()).decode(), "password": password})
            assert response.ok and response.json()["status"] == "OK", (response.status, response.json().get("error"))
            page.goto(base, wait_until="domcontentloaded")
            page.wait_for_function("typeof loadThemeSettings === 'function'")
            return page

        def read(page):
            return page.evaluate("() => loadThemeSettings('clienttest')")

        def write(page, command, **fields):
            response = page.request.post(api + command, form={"theme": "clienttest", **fields})
            assert response.ok and response.json()["status"] == "OK", (response.status, response.json().get("error"))
            return response.json()

        admin_password = secrets.token_hex(16)
        assert lab.login(server, password=admin_password)
        admin = login("admin", admin_password)
        viewer_password = secrets.token_hex(16)
        added = admin.request.get(api + "adduser", params={
            "username": "reader", "password": viewer_password, "enabled": "true",
            "rights": "0", "RemoteSharing": "false", "TabsEnabled": "31"})
        assert added.ok and added.json()["status"] == "OK"
        viewer = login("reader", viewer_password)
        assert viewer.request.get(api + "getsettings").status == 403
        assert read(viewer)["value"] == {}
        defaults = {"style": "dark", "size": 1}
        write(admin, "themesettings_setdefault", value=json.dumps(defaults))
        assert read(viewer)["value"] == defaults
        for overlay in ({"style": "light"}, {}):
            row = write(viewer, "themesettings_set", value=json.dumps(overlay),
                        lastupdate=read(viewer)["userToken"])
            result = read(viewer)
            assert result["value"] == overlay and result["userToken"] == row["lastupdate"]
            assert read(admin)["value"] == defaults
        write(viewer, "themesettings_set", reset="true")
        assert read(viewer) == {"value": defaults, "userToken": "", "perUser": True}
        browser.close()
        print("PASS theme client: default, private overlay, empty overlay, reset and permissions")


if __name__ == "__main__":
    main(sys.argv[1])
