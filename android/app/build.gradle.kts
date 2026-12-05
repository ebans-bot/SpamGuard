plugins {
    alias(libs.plugins.android.application)
}

android {
    namespace = "com.supptic.spamguard"
    compileSdk {
        version = release(37)
    }

    defaultConfig {
        applicationId = "com.supptic.spamguard"
        minSdk = 24
        targetSdk = 37
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            optimization {
                enable = true
                packageScope = setOf("androidx.**", "kotlin.**", "kotlinx.**")
            }
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
}

dependencies {
    implementation(libs.activity.ktx)
    implementation(libs.appcompat)
    implementation(libs.constraintlayout)
    implementation(libs.material)
    testImplementation(libs.junit)
    androidTestImplementation(libs.espresso.core)
    androidTestImplementation(libs.ext.junit)
    
	// Retrofit : communication avec le backend
    implementation 'com.squareup.retrofit2:retrofit:2.11.0'

    // Conversion JSON avec Gson
    implementation 'com.squareup.retrofit2:converter-gson:2.11.0'

    // OkHttp : client HTTP
    implementation 'com.squareup.okhttp3:okhttp:4.12.0'

    // ViewModel et LiveData
    implementation 'androidx.lifecycle:lifecycle-viewmodel:2.8.7'
    implementation 'androidx.lifecycle:lifecycle-livedata:2.8.7'
}