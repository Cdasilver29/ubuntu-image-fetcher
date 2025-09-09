#!/usr/bin/env python3
"""
Ubuntu-Inspired Image Fetcher
A tool for mindfully collecting images from the web with respect and security.

"I am because we are" - Ubuntu Philosophy
This program connects to the global community while respecting digital boundaries.
"""

import requests
import os
import hashlib
import mimetypes
from urllib.parse import urlparse
from pathlib import Path
import time

class UbuntuImageFetcher:
    """A respectful image fetcher embodying Ubuntu principles."""
    
    def __init__(self, base_dir="Fetched_Images"):
        self.base_dir = Path(base_dir)
        self.session = requests.Session()
        # Set a respectful User-Agent
        self.session.headers.update({
            'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Educational Tool)'
        })
        self.downloaded_hashes = set()
        self.max_file_size = 50 * 1024 * 1024  # 50MB limit
        
    def create_directory(self):
        """Create the fetched images directory with Ubuntu spirit."""
        try:
            self.base_dir.mkdir(exist_ok=True)
            print(f"📁 Directory '{self.base_dir}' ready for community sharing")
        except Exception as e:
            print(f"✗ Could not create directory: {e}")
            return False
        return True
    
    def validate_url(self, url):
        """Validate URL structure and safety."""
        try:
            parsed = urlparse(url)
            if not all([parsed.scheme, parsed.netloc]):
                return False, "Invalid URL format"
            
            if parsed.scheme not in ['http', 'https']:
                return False, "Only HTTP/HTTPS URLs are supported"
            
            # Basic security: avoid localhost and private IPs
            if 'localhost' in parsed.netloc or '127.0.0.1' in parsed.netloc:
                return False, "Local URLs not permitted for security"
                
            return True, "URL validated"
        except Exception as e:
            return False, f"URL validation error: {e}"
    
    def check_content_headers(self, response):
        """Check HTTP headers for content validation."""
        content_type = response.headers.get('Content-Type', '').lower()
        content_length = response.headers.get('Content-Length')
        
        # Verify it's an image
        if not content_type.startswith('image/'):
            return False, f"Not an image file. Content-Type: {content_type}"
        
        # Check file size
        if content_length:
            try:
                size = int(content_length)
                if size > self.max_file_size:
                    return False, f"File too large: {size} bytes (max: {self.max_file_size})"
            except ValueError:
                pass
        
        return True, content_type
    
    def generate_filename(self, url, content_type):
        """Generate appropriate filename from URL and content type."""
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        # If no filename or extension, generate one
        if not filename or '.' not in filename:
            # Get extension from content type
            ext = mimetypes.guess_extension(content_type)
            if not ext:
                ext = '.jpg'  # Default fallback
            
            if filename:
                filename = filename + ext
            else:
                # Generate filename from URL hash
                url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
                filename = f"ubuntu_image_{url_hash}{ext}"
        
        return filename
    
    def get_file_hash(self, content):
        """Calculate SHA-256 hash of file content for duplicate detection."""
        return hashlib.sha256(content).hexdigest()
    
    def is_duplicate(self, content_hash):
        """Check if image has already been downloaded."""
        return content_hash in self.downloaded_hashes
    
    def fetch_single_image(self, url, timeout=10):
        """Fetch a single image with Ubuntu mindfulness."""
        print(f"\n🌐 Connecting to: {url}")
        
        # Validate URL
        is_valid, message = self.validate_url(url)
        if not is_valid:
            print(f"✗ URL validation failed: {message}")
            return False
        
        try:
            # Make HEAD request first to check headers (respectful approach)
            head_response = self.session.head(url, timeout=timeout, allow_redirects=True)
            
            if head_response.status_code == 200:
                is_valid_content, content_info = self.check_content_headers(head_response)
                if not is_valid_content:
                    print(f"✗ Content validation failed: {content_info}")
                    return False
                
                print(f"📋 Content-Type: {content_info}")
            
            # Now fetch the actual content
            print("⬇️  Downloading with respect for the community...")
            response = self.session.get(url, timeout=timeout, stream=True)
            response.raise_for_status()
            
            # Download in chunks to handle large files responsibly
            content = b""
            downloaded_size = 0
            
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    content += chunk
                    downloaded_size += len(chunk)
                    
                    # Size check during download
                    if downloaded_size > self.max_file_size:
                        print(f"✗ File too large, stopping download at {downloaded_size} bytes")
                        return False
            
            # Check for duplicates
            content_hash = self.get_file_hash(content)
            if self.is_duplicate(content_hash):
                print("✗ Image already exists in collection (duplicate detected)")
                return False
            
            # Generate filename
            content_type = response.headers.get('Content-Type', 'image/jpeg')
            filename = self.generate_filename(url, content_type)
            filepath = self.base_dir / filename
            
            # Ensure filename is unique in directory
            counter = 1
            original_filepath = filepath
            while filepath.exists():
                name_part = original_filepath.stem
                ext_part = original_filepath.suffix
                filepath = self.base_dir / f"{name_part}_{counter}{ext_part}"
                counter += 1
            
            # Save the image
            with open(filepath, 'wb') as f:
                f.write(content)
            
            # Remember this hash
            self.downloaded_hashes.add(content_hash)
            
            print(f"✓ Successfully fetched: {filepath.name}")
            print(f"✓ Image saved to {filepath}")
            print(f"📊 File size: {len(content):,} bytes")
            
            return True
            
        except requests.exceptions.Timeout:
            print("✗ Connection timeout - the community server didn't respond in time")
        except requests.exceptions.ConnectionError:
            print("✗ Connection error - unable to reach the community server")
        except requests.exceptions.HTTPError as e:
            print(f"✗ HTTP error: {e}")
        except requests.exceptions.RequestException as e:
            print(f"✗ Request error: {e}")
        except Exception as e:
            print(f"✗ An unexpected error occurred: {e}")
        
        return False
    
    def fetch_multiple_images(self, urls):
        """Fetch multiple images with Ubuntu community spirit."""
        if not urls:
            print("No URLs provided")
            return
        
        print(f"\n🤝 Preparing to connect with {len(urls)} community resources...")
        successful = 0
        
        for i, url in enumerate(urls, 1):
            print(f"\n--- Processing image {i} of {len(urls)} ---")
            
            if self.fetch_single_image(url.strip()):
                successful += 1
            
            # Be respectful - small delay between requests
            if i < len(urls):
                print("⏳ Pausing respectfully before next request...")
                time.sleep(1)
        
        print(f"\n🎉 Community connection complete!")
        print(f"✓ Successfully fetched: {successful} images")
        print(f"✗ Failed: {len(urls) - successful} images")


def main():
    """Main function embodying Ubuntu principles."""
    print("=" * 60)
    print("🌍 Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web")
    print("\"I am because we are\" - Ubuntu Philosophy")
    print("=" * 60)
    
    fetcher = UbuntuImageFetcher()
    
    if not fetcher.create_directory():
        return
    
    # Ask user for single URL or multiple URLs
    print("\nChoose your approach:")
    print("1. Single image URL")
    print("2. Multiple image URLs (one per line, empty line to finish)")
    
    try:
        choice = input("\nEnter your choice (1 or 2): ").strip()
        
        if choice == '1':
            url = input("\nPlease enter the image URL: ").strip()
            if url:
                success = fetcher.fetch_single_image(url)
                if success:
                    print("\n🌟 Connection strengthened. Community enriched.")
                else:
                    print("\n💔 Connection challenged, but we remain united.")
            else:
                print("No URL provided")
        
        elif choice == '2':
            print("\nEnter URLs (one per line, press Enter on empty line to finish):")
            urls = []
            while True:
                url = input("URL: ").strip()
                if not url:
                    break
                urls.append(url)
            
            if urls:
                fetcher.fetch_multiple_images(urls)
                print("\n🌟 Community connections strengthened. Shared wisdom preserved.")
            else:
                print("No URLs provided")
        
        else:
            print("Invalid choice. Ubuntu teaches us to choose wisely.")
    
    except KeyboardInterrupt:
        print("\n\n🙏 Ubuntu Image Fetcher respectfully closed.")
        print("Remember: \"A person is a person through other persons.\"")
    except Exception as e:
        print(f"\n✗ An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()