import re
import urllib.parse
import urllib.request
import urllib.error
import http.cookiejar
import os


def main():
    port = int(os.environ.get("PORT", "8003"))
    url = f"http://localhost:{port}/admin/login/?next=/admin/"

    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

    # 1) Load the login page (this should set csrftoken cookie)
    req = urllib.request.Request(url, method="GET")
    try:
        resp = opener.open(req, timeout=10)
        html = resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        body = e.read(2000).decode("utf-8", "ignore")
        print("GET_ERROR_STATUS", e.code)
        print("GET_ERROR_BODY_START", body.replace("\n", " ")[:250])
        raise

    cookies = {c.name: c.value for c in jar}
    token_cookie = cookies.get("csrftoken")
    form_match = re.search(r'name="csrfmiddlewaretoken"\s+value="([^"]+)"', html)
    token_form = form_match.group(1) if form_match else None

    print("GET_STATUS", resp.status)
    print("HAS_CSRF_COOKIE", token_cookie is not None)
    print("CSRF_COOKIE_LEN", len(token_cookie) if token_cookie else 0)
    print("HAS_CSRF_FORM_TOKEN", token_form is not None)
    print("CSRF_FORM_TOKEN_LEN", len(token_form) if token_form else 0)

    # 2) Submit a POST using the tokens we captured
    data = urllib.parse.urlencode(
        {
            "username": "x",
            "password": "y",
            "csrfmiddlewaretoken": token_form or "",
            "next": "/admin/",
        }
    ).encode("utf-8")

    post_req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Referer": url,
        },
    )

    try:
        post_resp = opener.open(post_req, timeout=10)
        body = post_resp.read(200).decode("utf-8", "ignore")
        print("POST_STATUS", post_resp.status)
        print("POST_BODY_START", body.replace("\n", " ")[:180])
    except urllib.error.HTTPError as e:
        body = e.read(400).decode("utf-8", "ignore")
        print("POST_ERROR_STATUS", e.code)
        print("POST_BODY_START", body.replace("\n", " ")[:180])


if __name__ == "__main__":
    main()

