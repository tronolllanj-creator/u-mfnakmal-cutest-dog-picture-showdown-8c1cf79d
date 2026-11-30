import os
# cutest-dog-picture-showdown: our AI-generated cute dog picture, 1024x1024.
import shutil
import sys
import struct

def verify_jpeg(filepath):
    """Verify JPEG magic bytes and dimensions using SOF0/SOF1/SOF2 markers."""
    with open(filepath, 'rb') as f:
        header = f.read(2)
        if header != b'\xff\xd8':
            raise ValueError("Not a valid JPEG: incorrect magic bytes")
        
        while True:
            marker_prefix = f.read(1)
            if not marker_prefix:
                break
            if marker_prefix != b'\xff':
                continue
            
            # Read marker type (skip padding 0xFF bytes)
            marker = f.read(1)
            while marker == b'\xff':
                marker = f.read(1)
            if not marker:
                break
            
            marker_val = marker[0]
            # SOS (0xDA) or EOI (0xD9) mean no more segments with length
            if marker_val == 0xDA or marker_val == 0xD9:
                break
                
            # Standalone markers without length
            if marker_val == 0x01 or (0xD0 <= marker_val <= 0xD7):
                continue
                
            length_data = f.read(2)
            if len(length_data) < 2:
                raise ValueError("Truncated JPEG segment")
            length = struct.unpack('>H', length_data)[0]
            
            if marker_val in (0xC0, 0xC1, 0xC2):
                data = f.read(5)
                if len(data) < 5:
                    raise ValueError("Truncated JPEG SOF marker")
                _, height, width = struct.unpack('>BHH', data)
                return width, height
            else:
                f.seek(length - 2, os.SEEK_CUR)
                
    raise ValueError("Could not find JPEG SOF dimension marker")

def verify_png(filepath):
    """Verify PNG magic bytes and dimensions from IHDR chunk."""
    with open(filepath, 'rb') as f:
        magic = f.read(8)
        if magic != b'\x89PNG\r\n\x1a\n':
            raise ValueError("Not a valid PNG: incorrect magic bytes")
        
        # Read length of chunk (4 bytes), type (4 bytes)
        length_data = f.read(4)
        type_data = f.read(4)
        if len(length_data) < 4 or len(type_data) < 4:
            raise ValueError("Truncated PNG header")
            
        if type_data != b'IHDR':
            raise ValueError("First PNG chunk is not IHDR")
            
        ihdr_data = f.read(13)
        if len(ihdr_data) < 13:
            raise ValueError("Truncated PNG IHDR chunk")
            
        width, height = struct.unpack('>II', ihdr_data[0:8])
        return width, height

def main():
    # Resolve asset path relative to main.py
    script_dir = os.path.dirname(os.path.abspath(__file__))
    asset_path = os.path.join(script_dir, 'dog.jpg')
    
    # Get output directory from environment or default to /output
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    
    # Create output directory if needed
    os.makedirs(output_dir, exist_ok=True)
    
    # Destination file path
    dest_path = os.path.join(output_dir, 'entry.png')
    
    # Copy asset file
    if not os.path.exists(asset_path):
        print(f"Error: Asset file not found at {asset_path}", file=sys.stderr)
        sys.exit(1)
        
    shutil.copyfile(asset_path, dest_path)
    
    # Verify written file exists
    if not os.path.exists(dest_path):
        print(f"Error: Written file does not exist at {dest_path}", file=sys.stderr)
        sys.exit(1)
        
    # Check file size (at most 1048576 bytes)
    file_size = os.path.getsize(dest_path)
    max_size = 1048576
    if file_size > max_size:
        print(f"Error: File size {file_size} bytes exceeds maximum allowed {max_size} bytes", file=sys.stderr)
        sys.exit(1)
        
    # Verify magic bytes and dimensions (1024x1024)
    try:
        # Try parsing as PNG first, fall back to JPEG
        try:
            width, height = verify_png(dest_path)
        except Exception:
            width, height = verify_jpeg(dest_path)
            
        if width != 1024 or height != 1024:
            print(f"Error: Image dimensions are {width}x{height}, expected 1024x1024", file=sys.stderr)
            sys.exit(1)
    except Exception as e:
        print(f"Error: Failed to verify image format and dimensions: {e}", file=sys.stderr)
        sys.exit(1)
        
    # Print verified size
    print(f"Successfully verified entry.png: {file_size} bytes, 1024x1024")

if __name__ == '__main__':
    main()
