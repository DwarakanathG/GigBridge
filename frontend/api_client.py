
import requests

BASE_URL = "http://localhost:8080/api"
TIMEOUT = 10


def get_error_message(response):
    try:
        payload = response.json()
        if isinstance(payload, dict):
            return payload.get("message") or payload.get("detail") or "Something went wrong."
        return "Something went wrong."
    except (ValueError, AttributeError):
        return f"Request failed: {response.status_code}"


# -------------------------------
# GIG APIs
# -------------------------------

def get_gigs():
    try:
        response = requests.get(
            f"{BASE_URL}/gigs",
            timeout=TIMEOUT
        )
        if not response.ok:
            raise ValueError(get_error_message(response))
        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Cannot connect to GigBridge server. Check whether the backend is running."
        ) from error


def create_gig(gig_data):
    try:
        response = requests.post(
            f"{BASE_URL}/gigs",
            json=gig_data,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print("Could not create gig:", error)
        return None

def update_gig(gig_id, gig_data):
    try:
        response = requests.put(
            f"{BASE_URL}/gigs/{gig_id}",
            json=gig_data,
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not update the gig. Check whether the backend is running."
        ) from error


def delete_gig(gig_id):
    try:
        response = requests.delete(
            f"{BASE_URL}/gigs/{gig_id}",
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return True

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not delete the gig. Check whether the backend is running."
        ) from error

# -------------------------------
# AUTHENTICATION APIs
# -------------------------------


def update_gig(gig_id, gig_data):
    try:
        response = requests.put(
            f"{BASE_URL}/gigs/{gig_id}",
            json=gig_data,
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not update gig. Check the backend connection."
        ) from error


def delete_gig(gig_id):
    try:
        response = requests.delete(
            f"{BASE_URL}/gigs/{gig_id}",
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return True

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not delete gig. Check the backend connection."
        ) from error


def register_user(name, email, password, role):
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json={
                "name": name,
                "email": email,
                "password": password,
                "role": role
            },
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Cannot connect to GigBridge server. "
            "Check whether the backend is running."
        ) from error


def login_user(email, password):
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={
                "email": email,
                "password": password
            },
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Cannot connect to GigBridge server. "
            "Check whether the backend is running."
        ) from error


# -------------------------------
# ORDER APIs
# -------------------------------

def create_order(gig_id, buyer_id):
    try:
        response = requests.post(
            f"{BASE_URL}/orders",
            json={
                "gigId": gig_id,
                "buyerId": buyer_id
            },
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not connect to the GigBridge server."
        ) from error


def get_buyer_orders(buyer_id):
    try:
        response = requests.get(
            f"{BASE_URL}/orders/buyer/{buyer_id}",
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))
        return response.json()

    except requests.RequestException as error:
        raise ConnectionError("Could not load buyer orders from the server.") from error


def get_seller_orders(seller_id):
    try:
        response = requests.get(
            f"{BASE_URL}/orders/seller/{seller_id}",
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))
        return response.json()

    except requests.RequestException as error:
        raise ConnectionError("Could not load seller orders from the server.") from error


def update_order_status(order_id, seller_id, status):
    try:
        response = requests.put(
            f"{BASE_URL}/orders/{order_id}/status",
            json={
                "sellerId": seller_id,
                "status": status
            },
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not connect to the GigBridge server."
        ) from error


# -------------------------------
# SELLER PROFILE APIs
# -------------------------------

def create_seller_profile(user_id, profile_data):
    try:
        response = requests.post(
            f"{BASE_URL}/seller-profiles/{user_id}",
            json=profile_data,
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not save seller profile."
        ) from error


def get_seller_profile(user_id):
    try:
        response = requests.get(
            f"{BASE_URL}/seller-profiles/{user_id}",
            timeout=TIMEOUT
        )

        if response.status_code == 404:
            return None
        if not response.ok:
            raise ValueError(get_error_message(response))
        return response.json()

    except requests.RequestException as error:
        raise ConnectionError("Could not load the seller profile from the server.") from error


# -------------------------------
# SELLER SKILLS APIs
# -------------------------------

def add_seller_skill(profile_id, skill_name, proficiency_level):
    try:
        response = requests.post(
            f"{BASE_URL}/seller-skills/{profile_id}",
            json={
                "skillName": skill_name,
                "proficiencyLevel": proficiency_level
            },
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not add seller skill."
        ) from error


def get_seller_skills(profile_id):
    try:
        response = requests.get(
            f"{BASE_URL}/seller-skills/{profile_id}",
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))
        return response.json()

    except requests.RequestException as error:
        raise ConnectionError("Could not load seller skills from the server.") from error


# -------------------------------
# PORTFOLIO APIs
# -------------------------------

def add_portfolio_item(profile_id, portfolio_data):
    try:
        response = requests.post(
            f"{BASE_URL}/portfolio/{profile_id}",
            json=portfolio_data,
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not create portfolio item."
        ) from error


def get_portfolio_items(profile_id):
    try:
        response = requests.get(
            f"{BASE_URL}/portfolio/{profile_id}",
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))
        return response.json()

    except requests.RequestException as error:
        raise ConnectionError("Could not load portfolio projects from the server.") from error


def delete_portfolio_item(item_id, profile_id):
    try:
        response = requests.delete(
            f"{BASE_URL}/portfolio/{item_id}",
            params={"sellerProfileId": profile_id},
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return True

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not delete portfolio item."
        ) from error


# -------------------------------
# PORTFOLIO MEDIA APIs
# -------------------------------

def upload_portfolio_media(profile_id, item_id, file_path):
    try:
        with open(file_path, "rb") as file:
            response = requests.post(
                f"{BASE_URL}/portfolio/{profile_id}/{item_id}/media",
                files={
                    "file": (
                        file_path.split("\\")[-1],
                        file
                    )
                },
                timeout=TIMEOUT
            )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return response.json()

    except requests.RequestException as error:
        raise ConnectionError(
            "Could not upload portfolio media."
        ) from error

    except OSError as error:
        raise ValueError(
            f"Could not open selected file: {error}"
        ) from error


def get_portfolio_media(profile_id, item_id):
    """
    Retrieves portfolio image/video as binary data.
    The frontend can use this data to display the media.
    """
    try:
        response = requests.get(
            f"{BASE_URL}/portfolio/{profile_id}/{item_id}/media",
            timeout=TIMEOUT
        )

        if not response.ok:
            raise ValueError(get_error_message(response))

        return {
            "content": response.content,
            "content_type": response.headers.get(
                "Content-Type",
                "application/octet-stream"
            )
        }

    except requests.RequestException as error:
        raise ConnectionError("Could not retrieve portfolio media from the server.") from error
