from __future__ import annotations

from pathlib import Path
from textwrap import dedent


def build_sample_android_project(root: Path) -> Path:
    (root / "app" / "src" / "main" / "java" / "com" / "example" / "app").mkdir(parents=True, exist_ok=True)
    (root / "app" / "src" / "main" / "res" / "layout").mkdir(parents=True, exist_ok=True)
    (root / "app" / "src" / "main" / "res" / "navigation").mkdir(parents=True, exist_ok=True)
    (root / "app" / "src" / "main").mkdir(parents=True, exist_ok=True)

    (root / "app" / "src" / "main" / "AndroidManifest.xml").write_text(
        dedent(
            """\
            <manifest package="com.example.app" xmlns:android="http://schemas.android.com/apk/res/android" xmlns:app="http://schemas.android.com/apk/res-auto">
              <application>
                <activity android:name=".MainActivity">
                  <intent-filter>
                    <action android:name="android.intent.action.MAIN" />
                    <category android:name="android.intent.category.LAUNCHER" />
                  </intent-filter>
                </activity>
                <activity android:name=".DetailActivity" />
              </application>
            </manifest>
            """
        ),
        encoding="utf-8",
    )

    (root / "app" / "src" / "main" / "java" / "com" / "example" / "app" / "MainActivity.kt").write_text(
        dedent(
            """\
            package com.example.app

            import android.content.Intent
            import androidx.appcompat.app.AppCompatActivity

            class MainActivity : AppCompatActivity() {
                fun go() {
                    buttonOpen.setOnClickListener {
                        startActivity(Intent(this, DetailActivity::class.java))
                    }
                }
            }
            """
        ),
        encoding="utf-8",
    )

    (root / "app" / "src" / "main" / "java" / "com" / "example" / "app" / "DetailActivity.kt").write_text(
        dedent(
            """\
            package com.example.app

            import androidx.appcompat.app.AppCompatActivity

            class DetailActivity : AppCompatActivity()
            """
        ),
        encoding="utf-8",
    )

    (root / "app" / "src" / "main" / "res" / "layout" / "activity_main.xml").write_text(
        '<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android">'
        '<Button android:id="@+id/buttonOpen" android:text="Open" />'
        "</LinearLayout>",
        encoding="utf-8",
    )

    (root / "app" / "src" / "main" / "res" / "navigation" / "nav_graph.xml").write_text(
        dedent(
            """\
            <navigation xmlns:android="http://schemas.android.com/apk/res/android"
                xmlns:app="http://schemas.android.com/apk/res-auto"
                app:startDestination="@id/homeFragment">
                <fragment
                    android:id="@+id/homeFragment"
                    android:name="com.example.app.MainActivity"
                    android:label="Home">
                    <action
                        android:id="@+id/action_homeFragment_to_detailActivity"
                        app:destination="@id/detailActivity" />
                </fragment>
                <fragment
                    android:id="@+id/detailActivity"
                    android:name="com.example.app.DetailActivity"
                    android:label="Detail" />
            </navigation>
            """
        ),
        encoding="utf-8",
    )

    return root

