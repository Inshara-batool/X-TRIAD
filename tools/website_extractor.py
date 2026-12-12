import ipaddress
import socket
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup
from pydantic import HttpUrl

from models.business import BusinessCandidate
from models.website import WebsiteInformation


def check_website_safety(url: HttpUrl) -> HttpUrl:
    """
    Checks whether a website URL points to a publicly
    accessible destination rather than a private network.
    """

    # Check the URL scheme.
    if url.scheme not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    # Get the hostname.
    hostname = url.host

    if not hostname:
        raise ValueError("URL must contain a hostname.")

    # Reject local and internal hostnames.
    blocked_hostnames = {
        "localhost",
        "localhost.localdomain",
    }

    if hostname.lower() in blocked_hostnames:
        raise ValueError("Localhost addresses are not allowed.")

    if hostname.lower().endswith((".localhost", ".local", ".internal")):
        raise ValueError("Local or internal hostnames are not allowed.")

    # Resolve the hostname into IP addresses.
    try:
        addresses = socket.getaddrinfo(
            hostname,
            url.port or (443 if url.scheme == "https" else 80),
            type=socket.SOCK_STREAM,
        )
    except socket.gaierror as exc:
        raise ValueError("Unable to resolve website hostname.") from exc

    if not addresses:
        raise ValueError("Hostname did not resolve to an IP address.")

    # Reject private, loopback, reserved and non-public IP addresses.
    for address in addresses:
        ip_address = ipaddress.ip_address(address[4][0])

        if not ip_address.is_global:
            raise ValueError(
                f"Unsafe destination IP address: {ip_address}"
            )

    return url

def fetch_website(url: HttpUrl) -> httpx.Response:
    """
    Fetches website content using HTTPX with
    redirect and timeout protection.
    """

    current_url = str(check_website_safety(url))

    timeout = httpx.Timeout(15.0)

    with httpx.Client(
        timeout=timeout,
        follow_redirects=False,
        headers={
            "User-Agent": "X-TRIAD-Research-Agent/1.0"
        },
    ) as client:

        for redirect_count in range(6):

            response = client.get(current_url)

            # Return normal successful or error responses.
            if response.status_code not in {
                301, 302, 303, 307, 308
            }:
                return response

            # Stop after too many redirects.
            if redirect_count == 5:
                raise ValueError("Too many website redirects.")

            redirect_url = response.headers.get("location")

            if not redirect_url:
                raise ValueError("Redirect response has no destination.")

            # Resolve relative redirect URLs.
            next_url = urljoin(current_url, redirect_url)

            # Validate the new destination before requesting it.
            validated_url = HttpUrl(next_url)

            current_url = str(
                check_website_safety(validated_url)
            )

        raise ValueError("Website redirect limit exceeded.")



def handle_website_response(response: httpx.Response) -> str:
    """
    Validates an HTTP response and returns usable HTML content.
    """

    # Check HTTP status.
    if response.status_code != 200:
        raise ValueError(
            f"Website returned HTTP status {response.status_code}."
        )

    # Check content type.
    content_type = response.headers.get(
        "content-type", ""
    ).lower()

    if "text/html" not in content_type:
        raise ValueError(
            f"Unsupported content type: {content_type}"
        )

    # Check response size (maximum 2 MB).
    max_size = 2 * 1024 * 1024

    if len(response.content) > max_size:
        raise ValueError("Website response exceeds the 2 MB limit.")

    # Check for empty content.
    html_content = response.text.strip()

    if not html_content:
        raise ValueError("Website returned an empty HTML document.")

    return html_content


def parse_website_html(html_content: str) -> BeautifulSoup:
    """
    Parses HTML content into a BeautifulSoup document.
    """

    if not html_content or not html_content.strip():
        raise ValueError("HTML content cannot be empty.")

    soup = BeautifulSoup(html_content, "html.parser")

    if soup.html is None:
        raise ValueError("Invalid HTML document.")

    return soup


def extract_website_information(soup: BeautifulSoup) -> dict:
    """
    Extracts useful business-related information
    from a parsed webpage.
    """

    # Extract page title.
    page_title = (
        soup.title.get_text(strip=True)
        if soup.title
        else None
    )

    # Extract meta description.
    meta_tag = soup.find(
        "meta",
        attrs={"name": "description"}
    )

    meta_description = (
        meta_tag.get("content", "").strip()
        if meta_tag
        else None
    )

    # Remove unnecessary HTML elements.
    for element in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "noscript",
        "svg"
    ]):
        element.decompose()

    # Extract headings.
    headings = [
        heading.get_text(" ", strip=True)
        for heading in soup.find_all(
            ["h1", "h2", "h3"]
        )
        if heading.get_text(strip=True)
    ]

    # Extract paragraphs.
    paragraphs = [
        paragraph.get_text(" ", strip=True)
        for paragraph in soup.find_all("p")
        if paragraph.get_text(strip=True)
    ]

    # Extract general page text.
    page_text = soup.get_text(
        separator=" ",
        strip=True
    )

    # Limit extracted text.
    page_text = page_text[:12000]

    return {
        "page_title": page_title,
        "meta_description": meta_description,
        "headings": headings,
        "paragraphs": paragraphs,
        "page_text": page_text
    }


def structure_website_information(
    requested_url: HttpUrl,
    final_url: str,
    extracted_data: dict
) -> WebsiteInformation:
    """
    Converts extracted website information into
    a validated Pydantic model.
    """

    return WebsiteInformation(
        requested_url=requested_url,
        final_url=final_url,
        page_title=extracted_data["page_title"],
        meta_description=extracted_data["meta_description"],
        headings=extracted_data["headings"],
        paragraphs=extracted_data["paragraphs"],
        page_text=extracted_data["page_text"],
    )

def extract_candidate_website(
    candidate: BusinessCandidate
) -> WebsiteInformation:
    """
    Extracts website information from a business candidate.
    """

    # Prefer the official website when available.
    target_url = candidate.website or candidate.source_url

    # Fetch the webpage.
    response = fetch_website(target_url)

    # Validate the HTTP response.
    html_content = handle_website_response(response)

    # Parse the HTML.
    soup = parse_website_html(html_content)

    # Extract useful information.
    extracted_data = extract_website_information(soup)

    # Return structured website information.
    return structure_website_information(
        requested_url=target_url,
        final_url=str(response.url),
        extracted_data=extracted_data,
    )
