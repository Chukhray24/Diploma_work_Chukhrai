import os
import sys
import subprocess
import platform

def run_command(command, cwd=None):
    """Run a shell command and print the output."""
    print(f"Running: {command}")
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            check=True,
            text=True,
            capture_output=True
        )
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}", file=sys.stderr)
        if e.stdout:
            print("Stdout:", e.stdout, file=sys.stderr)
        if e.stderr:
            print("Stderr:", e.stderr, file=sys.stderr)
        return False

def setup_backend():
    """Set up the Django backend."""
    print("\n=== Setting up Django backend ===")
    
    # Create and activate virtual environment
    if not os.path.exists("venv"):
        print("Creating virtual environment...")
        if not run_command("python -m venv venv"):
            return False
    
    # Activate virtual environment and install requirements
    print("Installing Python dependencies...")
    pip_cmd = ".\\venv\\Scripts\\pip" if platform.system() == "Windows" else "./venv/bin/pip"
    if not run_command(f"{pip_cmd} install -r requirements.txt"):
        return False
    
    # Run migrations
    python_cmd = ".\\venv\\Scripts\\python" if platform.system() == "Windows" else "./venv/bin/python"
    if not run_command(f"{python_cmd} manage.py migrate"):
        return False
    
    # Create superuser (optional)
    if input("\nCreate superuser? (y/n): ").lower() == 'y':
        if not run_command(f"{python_cmd} manage.py createsuperuser"):
            print("Warning: Failed to create superuser", file=sys.stderr)
    
    # Load sample data
    if input("\nLoad sample data? (y/n): ").lower() == 'y':
        if not run_command(f"{python_cmd} manage.py init_sample_data"):
            print("Warning: Failed to load sample data", file=sys.stderr)
    
    return True

def setup_frontend():
    """Set up the React frontend."""
    print("\n=== Setting up React frontend ===")
    
    # Check if Node.js is installed
    if not run_command("node --version"):
        print("Node.js is not installed. Please install Node.js and try again.", file=sys.stderr)
        return False
    
    # Install npm dependencies
    if not os.path.exists("frontend"):
        print("Frontend directory not found. Skipping frontend setup.")
        return True
    
    print("Installing Node.js dependencies...")
    if not run_command("npm install", cwd="frontend"):
        return False
    
    return True

def main():
    print("=== Setting up Petri Net Simulator ===")
    
    if not setup_backend():
        print("\nBackend setup failed.", file=sys.stderr)
        sys.exit(1)
    
    if not setup_frontend():
        print("\nFrontend setup completed with warnings.", file=sys.stderr)
    
    print("\n=== Setup completed successfully! ===")
    print("\nTo start the development servers:")
    print("1. Backend: python manage.py runserver")
    print("2. Frontend: cd frontend && npm start")
    print("\nOpen http://localhost:3000 in your browser to access the application.")

if __name__ == "__main__":
    main()
