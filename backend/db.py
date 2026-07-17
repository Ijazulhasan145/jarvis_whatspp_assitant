import sqlite3

conn = sqlite3.connect("jarvis.db")
cursor = conn.cursor()

# Create tables
cursor.execute("CREATE TABLE IF NOT EXISTS sys_command(id integer primary key, name VARCHAR(100), path VARCHAR(1000))")
cursor.execute("CREATE TABLE IF NOT EXISTS web_command(id integer primary key, name VARCHAR(100), url VARCHAR(1000))")
cursor.execute("CREATE TABLE IF NOT EXISTS contacts (id INTEGER PRIMARY KEY, name VARCHAR(200), Phone VARCHAR(255), email VARCHAR(255) NULL)")

# Clean existing default entries to avoid duplicates
cursor.execute("DELETE FROM sys_command")
cursor.execute("DELETE FROM web_command")

# Insert default system commands
default_sys_commands = [
    ('notepad', 'notepad.exe'),
    ('calculator', 'calc.exe'),
    ('paint', 'mspaint.exe'),
    ('chrome', 'chrome.exe'),
    ('edge', 'msedge.exe'),
    ('word', 'winword.exe'),
    ('excel', 'excel.exe'),
]
cursor.executemany("INSERT INTO sys_command (name, path) VALUES (?, ?)", default_sys_commands)

# Insert default web commands
default_web_commands = [
    ('google', 'https://www.google.com'),
    ('youtube', 'https://www.youtube.com'),
    ('facebook', 'https://www.facebook.com'),
    ('github', 'https://github.com/Ijazulhasan145'),
    ('whatsapp', 'https://web.whatsapp.com/'),
]
cursor.executemany("INSERT INTO web_command (name, url) VALUES (?, ?)", default_web_commands)

# Clean existing contacts to avoid duplicates
cursor.execute("DELETE FROM contacts")

# Insert default contacts (Replace these examples with your own contacts!)
# Note: Provide phone number with the country code (e.g. 923001234567 for Pakistan, 91... for India)
default_contacts = [
    ('father', '923001234567'),
    ('mother', '923007654321'),
    ('friend', '923443701845'),
    ('Ejaz', '923443701845'),
]
cursor.executemany("INSERT INTO contacts (name, Phone) VALUES (?, ?)", default_contacts)

conn.commit()
conn.close()

print("Database initialized successfully with default commands and contacts!")
