# Ship a Portable Windows V1

V1 will officially support Windows 11 x64 as a portable folder containing a double-clickable executable and all required runtime assets, with no Python installation required and user data stored outside the program directory in the Windows per-user application-data location. Source code should remain portable, but macOS and Linux packages are outside V1 acceptance; a folder-based package is preferred over a single executable for faster startup, easier diagnosis, and fewer antivirus false positives.
