import shutil

# Even the higher-level file copying functions (shutil.copy(), shutil.copy2()) cannot copy all file metadata.

# shutil.copy('Final.pdf', 'Final_copy.pdf')
shutil.copy2('Final.pdf', 'Final_copy.pdf')
