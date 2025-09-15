[app]
# (str) Title of your application
title = ESL Spelling Practice

# (str) Package name
package.name = eslspelling

# (str) Package domain (needed for android/ios packaging)
package.domain = com.eslpractice

# (str) Source code where the main.py live
source.dir = .

# (str) Main script (should not include .py extension)
source.main = esl_practice_app

# (str) Application versioning (method 1)
version = 2.0

# (list) Application requirements - add all required libraries
requirements = python3,kivy,pyttsx3,plyer,android

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
#icon.filename = %(source.dir)s/data/icon.png

[buildozer]
# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1

[android]
# (str) Android arch to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
# You can specify multiple archs by separating with comma: arm64-v8a,armeabi-v7a
arch = arm64-v8a,armeabi-v7a

# (bool) enables Android adaptive icon support.
adaptive_icon = False

# (str) Android app theme, default is ok for Kivy-based app
# android.apptheme = "@android:style/Theme.NoTitleBar"

# (list) Permissions
android.permissions = RECORD_AUDIO,INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# (str) Android API to use
android.api = 31

# (str) Minimum API your APK will support.
android.minapi = 21

# (str) Android SDK version to use
android.sdk = 31

# (str) Android NDK version to use
android.ndk = 25b

# (bool) Use --private data storage (True) or --dir public storage (False)
android.private_storage = True

# (str) Android entry point, default is ok for Kivy-based app
# android.entrypoint = org.kivy.android.PythonActivity

# (str) Full name including package path of the Java class that implements Android Activity
# use that parameter together with android.entrypoint to set custom Java class instead of PythonActivity
# android.activity_class_name = org.kivy.android.PythonActivity

# (str) Extra xml to write directly inside the <manifest> element of AndroidManifest.xml
# use that parameter to provide a filename from where the xml data will be read
# android.extra_manifest_xml = %(source.dir)s/src/android/extra_manifest.xml

# (str) Extra xml to write directly inside the <application> element of AndroidManifest.xml
# use that parameter to provide a filename from where the xml data will be read
# android.extra_application_xml = %(source.dir)s/src/android/extra_application.xml

# (str) Full name including package path of the Java class that implements Python Service
# use that parameter to set custom Java class instead of PythonService
# android.service_class_name = org.kivy.android.PythonService

# (str) Android app theme, default is ok for Kivy-based app
# android.apptheme = "@android:style/Theme.NoTitleBar"

# (list) Pattern to whitelist for the whole project
# android.whitelist =

# (str) Path to a custom whitelist file
# android.whitelist_src =

# (str) Path to a custom blacklist file
# android.blacklist_src =

# (list) List of Java .jar files to add to the libs so that pyjnius can access
# their classes. Don't add jars that you do not need, since extra jars can slow
# down the build process. Allows wildcards matching, for example:
# OUYA-ODK/libs/*.jar
# android.add_jars = foo.jar,bar.jar,path/to/more/*.jar

# (list) List of Java files to add to the android project (can be java or a
# directory containing the files)
# android.add_src =

# (list) Android AAR archives to add
# android.add_aars =

# (list) Put these files or directories in the apk assets directory.
# Either form may be used, and assets need not be in 'source.include_exts'.
# 1) android.add_assets = file1.txt,local/file2.txt  (relative to source.dir)
# 2) android.add_assets = /abs/path/to/file1.txt,/abs/path/to/local/file2.txt
# android.add_assets =

# (list) Put these files or directories in the apk res directory.
# The option may be used in three ways, the value may contain one or zero ':'
# Some examples:
# 1) A file to include, from the same directory as this spec:
#        android.add_resources = my_icons/all-inclusive.png:drawable/all_inclusive.png
# 2) A directory, from the same directory as this spec:
#        android.add_resources = my_icons:drawable
# 3) A directory, from an absolute path:
#        android.add_resources = /abs/path/to/my_icons:drawable
# android.add_resources =

# (list) Gradle dependencies to add
# android.gradle_dependencies =

# (bool) Enable AndroidX support. Enable when 'android.gradle_dependencies'
# contains an 'androidx' package, or any package from Kotlin source.
# android.enable_androidx requires android.api >= 28
# android.enable_androidx = True

# (str) The Android arch to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
# In past, was `android.arch` as we weren't supporting builds for multiple archs at the same time.
# android.archs = arm64-v8a,armeabi-v7a

# (int) overrides automatic versionCode computation (used in build.gradle)
# this is not the same as app version and should only be edited if you know what you're doing
# android.numeric_version = 1

# (bool) disables the generation of the debug keystore, forces the use of the
# release keystore for debug builds (i.e. the debug build will be signed with
# the release key)
# android.debug_keystore = True

# (str) Android logcat filters to use
# android.logcat_filters = *:S python:D

# (bool) Android logcat only display log for tags specified in
# android.logcat_filters, if False it will display all tags.
# android.logcat_pid_only = False

# (str) Android additional adb arguments
# android.adb_args = -H host.docker.internal

# (bool) Copy library instead of making a libpymodules.so
# android.copy_libs = 1

# (list) The Android application meta-data to set (key=value format)
# android.meta_data =

# (str) Android library project to add (will be added in the
# project.properties automatically.)
# android.library_references = @(name)

# (str) Android shared library which will be added to AndroidManifest.xml using <uses-library> tag
# android.uses_library =

[buildozer:linux]
# (str) Command used to run the python binary for Linux
# python_command = python3

# (bool) Enable Android auto backup feature (Android API >=23)
android.allow_backup = True

# (str) Android XML file of android backup rules (you need to enable android.allow_backup first)
# android.backup_rules =

# (str) The format used to package the app for release mode (aab or apk).
# android.release_artifact = apk

# (str) The format used to package the app for debug mode (apk).  
# android.debug_artifact = apk