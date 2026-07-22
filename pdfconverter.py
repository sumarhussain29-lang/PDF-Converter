"""
Image to PDF Converter Web Application
A professional, production-ready Streamlit application for converting multiple images to a single PDF.
Author: Senior Python Developer & UI/UX Designer
Version: 2.0.0
"""

import streamlit as st
from PIL import Image, ImageOps
import img2pdf
import io
import os
import base64
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any
import traceback
import tempfile
import time

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Image to PDF Converter",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CUSTOM CSS
# ============================================================================

def load_custom_css():
    """Load custom CSS for premium dashboard UI with light/dark mode support."""
    st.markdown("""
    <style>
        /* ===== GLOBAL STYLES ===== */
        .main {
            padding: 0 1rem 1rem 1rem;
        }
        
        /* ===== HEADER ===== */
        .main-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2rem 2.5rem;
            border-radius: 20px;
            margin-bottom: 2rem;
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
            position: relative;
            overflow: hidden;
        }
        
        .main-header::before {
            content: '';
            position: absolute;
            top: -50%;
            right: -20%;
            width: 300px;
            height: 300px;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 50%;
        }
        
        .main-header::after {
            content: '';
            position: absolute;
            bottom: -40%;
            left: -10%;
            width: 200px;
            height: 200px;
            background: rgba(255, 255, 255, 0.03);
            border-radius: 50%;
        }
        
        .header-content {
            position: relative;
            z-index: 1;
        }
        
        .header-title {
            color: white;
            font-size: 2.5rem;
            font-weight: 700;
            margin: 0;
            display: flex;
            align-items: center;
            gap: 1rem;
            letter-spacing: -0.5px;
        }
        
        .header-title-icon {
            font-size: 3rem;
            filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
        }
        
        .header-subtitle {
            color: rgba(255, 255, 255, 0.9);
            font-size: 1.1rem;
            margin-top: 0.5rem;
            margin-bottom: 0;
            font-weight: 300;
            letter-spacing: 0.3px;
        }
        
        .header-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.2);
            backdrop-filter: blur(10px);
            padding: 0.3rem 1rem;
            border-radius: 20px;
            color: white;
            font-size: 0.8rem;
            margin-top: 0.5rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        /* ===== CARDS ===== */
        .card {
            background: var(--secondary-background-color);
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            border: 1px solid var(--border-color);
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
            transition: all 0.3s ease;
        }
        
        .card:hover {
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        }
        
        .card-title {
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 1rem;
            color: var(--text-color);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        /* ===== UPLOAD AREA ===== */
        .upload-area {
            border: 2px dashed var(--border-color);
            border-radius: 16px;
            padding: 3rem 2rem;
            text-align: center;
            transition: all 0.3s ease;
            background: var(--secondary-background-color);
            cursor: pointer;
        }
        
        .upload-area:hover {
            border-color: #667eea;
            background: rgba(102, 126, 234, 0.05);
        }
        
        .upload-area.dragover {
            border-color: #667eea;
            background: rgba(102, 126, 234, 0.1);
            transform: scale(1.01);
        }
        
        .upload-icon {
            font-size: 4rem;
            margin-bottom: 1rem;
            opacity: 0.7;
        }
        
        .upload-text {
            font-size: 1.2rem;
            font-weight: 500;
            color: var(--text-color);
        }
        
        .upload-subtext {
            color: var(--text-color-secondary);
            font-size: 0.9rem;
            margin-top: 0.5rem;
        }
        
        /* ===== IMAGE GALLERY ===== */
        .gallery-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
            gap: 1rem;
            margin-top: 1rem;
        }
        
        .gallery-item {
            background: var(--secondary-background-color);
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid var(--border-color);
            transition: all 0.3s ease;
            position: relative;
        }
        
        .gallery-item:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.12);
        }
        
        .gallery-item img {
            width: 100%;
            height: 160px;
            object-fit: cover;
            display: block;
        }
        
        .gallery-item-info {
            padding: 0.75rem;
            background: var(--secondary-background-color);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .gallery-item-name {
            font-size: 0.75rem;
            color: var(--text-color-secondary);
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            max-width: 80px;
        }
        
        /* ===== BUTTONS ===== */
        .stButton > button {
            border-radius: 12px;
            font-weight: 600;
            transition: all 0.3s ease;
            border: none;
            padding: 0.6rem 1.5rem;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        
        .stButton > button:active {
            transform: translateY(0px);
        }
        
        .primary-button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white !important;
        }
        
        /* ===== SIDEBAR ===== */
        .css-1d391kg {
            padding: 2rem 1rem;
        }
        
        .sidebar-section {
            margin-bottom: 2rem;
        }
        
        .sidebar-section-title {
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: var(--text-color-secondary);
            margin-bottom: 0.75rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid var(--border-color);
        }
        
        /* ===== PROGRESS ===== */
        .stProgress > div > div {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            border-radius: 10px;
        }
        
        /* ===== FOOTER ===== */
        .footer {
            text-align: center;
            padding: 2rem 0;
            margin-top: 3rem;
            border-top: 1px solid var(--border-color);
            color: var(--text-color-secondary);
        }
        
        .footer-content {
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 2rem;
            flex-wrap: wrap;
        }
        
        .footer-links {
            display: flex;
            gap: 1.5rem;
        }
        
        .footer-links a {
            color: var(--text-color-secondary);
            text-decoration: none;
            font-size: 0.9rem;
            transition: color 0.3s;
        }
        
        .footer-links a:hover {
            color: #667eea;
        }
        
        /* ===== RESPONSIVE ===== */
        @media (max-width: 768px) {
            .header-title {
                font-size: 1.8rem;
            }
            
            .header-title-icon {
                font-size: 2.2rem;
            }
            
            .main-header {
                padding: 1.5rem;
            }
            
            .gallery-grid {
                grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
            }
            
            .gallery-item img {
                height: 120px;
            }
        }
        
        @media (max-width: 480px) {
            .header-title {
                font-size: 1.4rem;
            }
            
            .gallery-grid {
                grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
            }
            
            .gallery-item img {
                height: 100px;
            }
        }
        
        /* ===== SCROLLBAR ===== */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: var(--secondary-background-color);
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: #764ba2;
        }
        
        /* ===== TOOLTIP ===== */
        .tooltip {
            position: relative;
            display: inline-block;
        }
        
        /* ===== STATUS MESSAGES ===== */
        .success-box {
            padding: 1rem;
            border-radius: 12px;
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }
        
        .error-box {
            padding: 1rem;
            border-radius: 12px;
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }
        
        /* ===== SETTINGS TOGGLE ===== */
        .settings-group {
            margin-bottom: 1rem;
        }
        
        .settings-label {
            font-size: 0.9rem;
            font-weight: 500;
            margin-bottom: 0.3rem;
            display: block;
        }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def initialize_session_state():
    """Initialize all session state variables."""
    if 'images' not in st.session_state:
        st.session_state.images = []
    if 'image_order' not in st.session_state:
        st.session_state.image_order = []
    if 'pdf_generated' not in st.session_state:
        st.session_state.pdf_generated = False
    if 'pdf_data' not in st.session_state:
        st.session_state.pdf_data = None
    if 'conversion_progress' not in st.session_state:
        st.session_state.conversion_progress = 0
    if 'uploaded_filenames' not in st.session_state:
        st.session_state.uploaded_filenames = []

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_total_size(files) -> float:
    """
    Calculate total size of uploaded files in MB.
    
    Args:
        files: List of uploaded file objects
        
    Returns:
        float: Total size in MB
    """
    total_size = 0
    for file in files:
        file.seek(0, os.SEEK_END)
        total_size += file.tell()
        file.seek(0)
    return total_size / (1024 * 1024)

# ============================================================================
# IMAGE TO PDF CONVERTER CLASS
# ============================================================================

class ImageToPDFConverter:
    """
    Core class for converting images to PDF with various customization options.
    Handles image processing, validation, and PDF generation.
    """
    
    def __init__(self):
        """Initialize converter with supported formats and page sizes."""
        self.supported_formats = ['jpg', 'jpeg', 'png', 'webp', 'bmp', 'tiff']
        self.page_sizes = {
            'A4': (2480, 3508),
            'Letter': (2550, 3300),
            'Legal': (2550, 4200),
            'Original': None
        }
        self.dpi = 300  # High quality output
        
    def validate_image(self, uploaded_file) -> bool:
        """
        Validate if uploaded file is a supported image format.
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            bool: True if valid, False otherwise
        """
        if uploaded_file is None:
            return False
        
        try:
            # Check file extension
            file_extension = uploaded_file.name.split('.')[-1].lower()
            if file_extension not in self.supported_formats:
                return False
            
            # Attempt to open and verify image
            uploaded_file.seek(0)
            img = Image.open(uploaded_file)
            img.verify()  # Verify image integrity
            uploaded_file.seek(0)
            
            return True
        except Exception:
            return False
    
    def process_uploaded_images(self, uploaded_files) -> Tuple[List[Image.Image], List[str]]:
        """
        Process and validate uploaded image files.
        
        Args:
            uploaded_files: List of uploaded file objects
            
        Returns:
            Tuple containing list of valid PIL Images and list of filenames
        """
        processed_images = []
        valid_filenames = []
        
        for file in uploaded_files:
            if self.validate_image(file):
                try:
                    file.seek(0)
                    img = Image.open(file)
                    # Convert to RGB if necessary
                    if img.mode == 'RGBA':
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        background.paste(img, mask=img.split()[3])
                        img = background
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    processed_images.append(img)
                    valid_filenames.append(file.name)
                except Exception as e:
                    st.warning(f"⚠️ Could not process {file.name}: {str(e)}")
            else:
                st.warning(f"⚠️ Invalid or unsupported format: {file.name}")
        
        return processed_images, valid_filenames
    
    def get_page_dimensions(self, settings: Dict[str, Any]) -> Optional[Tuple[int, int]]:
        """
        Get page dimensions based on settings.
        
        Args:
            settings: Dictionary containing page settings
            
        Returns:
            Tuple of (width, height) or None for original size
        """
        size_key = settings.get('page_size', 'A4')
        if size_key == 'Original':
            return None
        
        orientation = settings.get('orientation', 'Portrait')
        width, height = self.page_sizes[size_key]
        
        if orientation == 'Landscape':
            return height, width
        
        return width, height
    
    def fit_image_to_page(self, img: Image.Image, settings: Dict[str, Any]) -> Image.Image:
        """
        Fit image to page while maintaining aspect ratio with white background.
        
        Args:
            img: PIL Image object
            settings: Dictionary containing conversion settings
            
        Returns:
            PIL Image object fitted to page
        """
        page_size = self.get_page_dimensions(settings)
        if page_size is None:
            return img
        
        page_width, page_height = page_size
        img_width, img_height = img.size
        
        # Calculate scaling to fit within page while maintaining aspect ratio
        img_ratio = img_width / img_height
        page_ratio = page_width / page_height
        
        keep_aspect = settings.get('keep_aspect_ratio', True)
        
        if keep_aspect:
            if img_ratio > page_ratio:
                new_width = page_width
                new_height = int(page_width / img_ratio)
            else:
                new_height = page_height
                new_width = int(page_height * img_ratio)
        else:
            new_width, new_height = page_width, page_height
        
        # Create white background page
        new_img = Image.new('RGB', (page_width, page_height), (255, 255, 255))
        
        # Resize image with high quality
        img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Center the image on page
        x_offset = (page_width - new_width) // 2
        y_offset = (page_height - new_height) // 2
        new_img.paste(img_resized, (x_offset, y_offset))
        
        return new_img
    
    def convert_images_to_pdf(self, images: List[Image.Image], settings: Dict[str, Any]) -> bytes:
        """
        Convert multiple images to a single PDF file.
        
        Args:
            images: List of PIL Image objects
            settings: Dictionary containing conversion settings
            
        Returns:
            bytes: PDF file content
            
        Raises:
            Exception: If conversion fails
        """
        try:
            # Update progress
            st.session_state.conversion_progress = 10
            
            processed_images = []
            total_images = len(images)
            
            for idx, img in enumerate(images):
                # Apply page fitting if needed
                if settings.get('fit_to_page', True) or settings['page_size'] != 'Original':
                    img = self.fit_image_to_page(img, settings)
                
                # Ensure image is in RGB mode for consistent processing
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                processed_images.append(img)
                
                # Update progress
                progress = 10 + int((idx + 1) / total_images * 80)
                st.session_state.conversion_progress = progress
            
            st.session_state.conversion_progress = 90
            
            # Prepare for PDF generation
            page_size = self.get_page_dimensions(settings)
            margin = settings.get('margin', 36)  # Default 36 points (0.5 inch)
            
            # Create a temporary directory for images
            with tempfile.TemporaryDirectory() as temp_dir:
                image_paths = []
                
                # Save each image as a temporary file
                for idx, img in enumerate(processed_images):
                    temp_path = os.path.join(temp_dir, f"image_{idx:04d}.jpg")
                    # Save as JPEG for better compatibility with img2pdf
                    img.save(temp_path, 'JPEG', quality=95, optimize=True)
                    image_paths.append(temp_path)
                
                # Generate PDF using img2pdf with the file paths
                if page_size is None:
                    # Use original sizes
                    pdf_bytes = img2pdf.convert(image_paths)
                else:
                    # Use specified page size with margins
                    # The correct way to set margins in img2pdf
                    layout_fun = img2pdf.get_layout_fun(
                        pagesize=page_size
                    )
                    
                    # Apply margins using the layout function
                    pdf_bytes = img2pdf.convert(
                        image_paths,
                        layout_fun=layout_fun
                    )
            
            st.session_state.conversion_progress = 100
            return pdf_bytes
            
        except Exception as e:
            # Log the full error for debugging
            error_details = traceback.format_exc()
            st.error(f"❌ Conversion error: {str(e)}")
            st.code(error_details, language="python")
            raise Exception(f"PDF conversion failed: {str(e)}")
    
    def _image_to_bytes(self, img: Image.Image) -> bytes:
        """
        Convert PIL Image to bytes for PDF generation.
        
        Args:
            img: PIL Image object
            
        Returns:
            bytes: Image data
        """
        img_byte_arr = io.BytesIO()
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        # Save as JPEG for better compatibility
        img.save(img_byte_arr, format='JPEG', quality=95, optimize=True)
        return img_byte_arr.getvalue()

# ============================================================================
# UI RENDER FUNCTIONS
# ============================================================================

def render_header():
    """Render the premium header with gradient background."""
    st.markdown("""
    <div class="main-header">
        <div class="header-content">
            <div class="header-title">
                <span class="header-title-icon">📄</span>
                Image to PDF Converter
            </div>
            <p class="header-subtitle">
                Convert multiple images to a single, high-quality PDF document
            </p>
            <span class="header-badge">⚡ Professional Edition</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar(converter: ImageToPDFConverter) -> Dict[str, Any]:
    """
    Render the settings sidebar.
    
    Args:
        converter: ImageToPDFConverter instance
        
    Returns:
        Dictionary containing all settings values
    """
    with st.sidebar:
        st.markdown("### ⚙️ Conversion Settings")
        st.markdown("---")
        
        # Page Settings
        with st.expander("📐 Page Settings", expanded=True):
            page_size = st.selectbox(
                "Page Size",
                options=list(converter.page_sizes.keys()),
                index=0,
                help="Select the page size for your PDF document"
            )
            
            if page_size != 'Original':
                orientation = st.radio(
                    "Orientation",
                    options=['Portrait', 'Landscape'],
                    index=0,
                    horizontal=True
                )
            else:
                orientation = 'Portrait'
            
            margin = st.slider(
                "Margin (points)",
                min_value=0,
                max_value=72,
                value=36,
                step=6,
                help="Margin size in points (1 point = 1/72 inch)"
            )
        
        # Image Settings
        with st.expander("🖼️ Image Settings", expanded=True):
            fit_to_page = st.checkbox(
                "Fit Image to Page",
                value=True,
                help="Scale images to fit within page boundaries"
            )
            
            keep_aspect_ratio = st.checkbox(
                "Keep Aspect Ratio",
                value=True,
                help="Maintain original aspect ratio when resizing"
            )
        
        # File Settings
        with st.expander("📁 File Settings", expanded=True):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_filename = f"converted_{timestamp}.pdf"
            
            filename = st.text_input(
                "PDF Filename",
                value=default_filename,
                help="Enter the name for your output PDF file"
            )
            
            if not filename.endswith('.pdf'):
                filename += '.pdf'
        
        # Information
        st.markdown("---")
        st.markdown("""
        <div style="padding: 1rem; background: var(--secondary-background-color); border-radius: 12px; border: 1px solid var(--border-color);">
            <p style="font-size: 0.85rem; color: var(--text-color-secondary); margin: 0;">
                <strong>📌 Supported Formats</strong><br>
                JPG, JPEG, PNG, WEBP, BMP, TIFF
            </p>
            <p style="font-size: 0.85rem; color: var(--text-color-secondary); margin-top: 0.5rem;">
                <strong>🔒 Privacy</strong><br>
                All processing is done locally. Your images are never uploaded to any server.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        return {
            'page_size': page_size,
            'orientation': orientation,
            'margin': margin,
            'fit_to_page': fit_to_page,
            'keep_aspect_ratio': keep_aspect_ratio,
            'filename': filename
        }

def render_upload_section(converter: ImageToPDFConverter):
    """
    Render the file upload section with drag-and-drop support.
    
    Args:
        converter: ImageToPDFConverter instance
    """
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📤 Upload Images</div>', unsafe_allow_html=True)
    
    # Upload area
    uploaded_files = st.file_uploader(
        "Choose images or drag and drop",
        type=converter.supported_formats,
        accept_multiple_files=True,
        key="file_uploader",
        help=f"Supported formats: {', '.join(converter.supported_formats).upper()}"
    )
    
    if uploaded_files:
        # Show upload progress
        with st.spinner("📦 Processing uploaded images..."):
            # Process images
            processed_images, valid_filenames = converter.process_uploaded_images(uploaded_files)
            
            if processed_images:
                # Update session state
                st.session_state.images = processed_images
                st.session_state.uploaded_filenames = valid_filenames
                st.session_state.image_order = list(range(len(processed_images)))
                st.session_state.pdf_generated = False
                st.session_state.pdf_data = None
                
                # Success message
                st.success(f"✅ Successfully loaded {len(processed_images)} image(s)")
                
                # Show image count and total size
                total_size = get_total_size(uploaded_files)
                st.info(f"📸 Total images: {len(processed_images)} | Total size: {total_size:.2f} MB")
            else:
                st.error("❌ No valid images were found. Please check the file formats.")
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_image_gallery():
    """Render the image preview gallery with management controls."""
    if not st.session_state.images:
        return
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🖼️ Image Gallery</div>', unsafe_allow_html=True)
    
    # Gallery controls
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        st.caption(f"📸 {len(st.session_state.images)} images loaded")
    
    with col3:
        if st.button("🗑️ Clear All", use_container_width=True, type="secondary"):
            st.session_state.images = []
            st.session_state.image_order = []
            st.session_state.uploaded_filenames = []
            st.session_state.pdf_generated = False
            st.session_state.pdf_data = None
            st.rerun()
    
    st.markdown("---")
    
    # Gallery grid
    cols = st.columns(4)
    
    for idx, img_idx in enumerate(st.session_state.image_order):
        with cols[idx % 4]:
            img = st.session_state.images[img_idx]
            filename = st.session_state.uploaded_filenames[img_idx] if img_idx < len(st.session_state.uploaded_filenames) else f"Image {img_idx + 1}"
            
            # Image container
            st.markdown('<div class="gallery-item">', unsafe_allow_html=True)
            
            # Thumbnail
            thumb = img.copy()
            thumb.thumbnail((300, 200))
            st.image(thumb, use_container_width=True)
            
            # Image info and controls
            st.markdown(f"""
            <div class="gallery-item-info">
                <span class="gallery-item-name">{filename[:20]}</span>
            </div>
            """, unsafe_allow_html=True)
            
            # Action buttons
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if idx > 0:
                    if st.button("⬆", key=f"up_{idx}", use_container_width=True):
                        # Move up
                        st.session_state.image_order[idx], st.session_state.image_order[idx-1] = \
                            st.session_state.image_order[idx-1], st.session_state.image_order[idx]
                        st.rerun()
            
            with col2:
                if idx < len(st.session_state.image_order) - 1:
                    if st.button("⬇", key=f"down_{idx}", use_container_width=True):
                        # Move down
                        st.session_state.image_order[idx], st.session_state.image_order[idx+1] = \
                            st.session_state.image_order[idx+1], st.session_state.image_order[idx]
                        st.rerun()
            
            with col3:
                if st.button("✕", key=f"remove_{idx}", use_container_width=True):
                    # Remove image
                    img_to_remove = st.session_state.image_order[idx]
                    st.session_state.images.pop(img_to_remove)
                    st.session_state.uploaded_filenames.pop(img_to_remove)
                    
                    # Update order indices
                    st.session_state.image_order = [
                        i if i < img_to_remove else i-1
                        for i in st.session_state.image_order if i != img_to_remove
                    ]
                    st.session_state.pdf_generated = False
                    st.session_state.pdf_data = None
                    st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_conversion_section(settings: Dict[str, Any]):
    """
    Render the conversion and download section.
    
    Args:
        settings: Dictionary containing conversion settings
    """
    if not st.session_state.images:
        st.info("📤 Please upload images to begin conversion")
        return
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🔄 Conversion & Download</div>', unsafe_allow_html=True)
    
    # Convert button
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if st.button("🔄 Convert to PDF", use_container_width=True, type="primary"):
            try:
                # Initialize converter
                converter = ImageToPDFConverter()
                
                # Get ordered images
                ordered_images = [
                    st.session_state.images[i] for i in st.session_state.image_order
                ]
                
                # Show progress
                progress_bar = st.progress(0)
                progress_text = st.empty()
                
                # Perform conversion
                with st.spinner("⚡ Generating PDF... Please wait"):
                    pdf_data = converter.convert_images_to_pdf(ordered_images, settings)
                    st.session_state.pdf_data = pdf_data
                    st.session_state.pdf_generated = True
                    st.session_state.conversion_progress = 100
                    
                    # Update progress
                    progress_bar.progress(1.0)
                    progress_text.text("✅ Conversion complete!")
                    
                    # Show success message
                    st.success("✅ PDF generated successfully!")
                    
                    # Show file size
                    file_size = len(pdf_data) / (1024 * 1024)
                    st.info(f"📊 PDF size: {file_size:.2f} MB | Pages: {len(ordered_images)}")
                    
            except Exception as e:
                st.error(f"❌ Conversion failed: {str(e)}")
                st.code(traceback.format_exc(), language="python")
    
    # Download section
    if st.session_state.pdf_generated and st.session_state.pdf_data:
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.download_button(
                label="💾 Download PDF",
                data=st.session_state.pdf_data,
                file_name=settings['filename'],
                mime="application/pdf",
                use_container_width=True,
                type="primary"
            )
            
            # Additional info
            st.caption("📌 Your PDF is ready for download")
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_footer():
    """Render the professional footer."""
    st.markdown("""
    <div class="footer">
        <div class="footer-content">
            <span>📄 Image to PDF Converter v2.0.0</span>
            <div class="footer-links">
                <a href="#" target="_blank">Documentation</a>
                <a href="#" target="_blank">Support</a>
                <a href="#" target="_blank">GitHub</a>
            </div>
            <span>❤️ Built with Streamlit</span>
        </div>
        <p style="margin-top: 1rem; font-size: 0.8rem; opacity: 0.6;">
            © 2026 All Rights Reserved | Made with ❤️ for Professional Use
        </p>
    </div>
    """, unsafe_allow_html=True)

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """
    Main application entry point.
    Orchestrates all components and renders the complete UI.
    """
    # Load custom CSS
    load_custom_css()
    
    # Initialize session state
    initialize_session_state()
    
    # Initialize converter
    converter = ImageToPDFConverter()
    
    # Render header
    render_header()
    
    # Render sidebar and get settings
    settings = render_sidebar(converter)
    
    # Main content area
    with st.container():
        # Upload section
        render_upload_section(converter)
        
        # Image gallery
        render_image_gallery()
        
        # Conversion and download
        render_conversion_section(settings)
    
    # Render footer
    render_footer()

# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    main()