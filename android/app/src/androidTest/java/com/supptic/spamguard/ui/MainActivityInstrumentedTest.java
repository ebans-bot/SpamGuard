package com.supptic.spamguard.ui;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import android.view.View;
import android.widget.EditText;

import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;

import com.google.android.material.button.MaterialButton;
import com.google.android.material.textfield.TextInputLayout;
import com.supptic.spamguard.R;

import org.junit.Test;
import org.junit.runner.RunWith;

@RunWith(AndroidJUnit4.class)
public class MainActivityInstrumentedTest {
    @Test
    public void accueilAfficheLeChampEtLeBoutonAnalyse() {
        ActivityScenario<MainActivity> scenario = ActivityScenario.launch(MainActivity.class);
        try {
            scenario.onActivity(activity -> {
                TextInputLayout champ = activity.findViewById(R.id.tilMessage);
                MaterialButton bouton = activity.findViewById(R.id.btnAnalyser);

                assertNotNull(champ);
                assertNotNull(bouton);
                assertEquals(activity.getString(R.string.hint_message), champ.getHint().toString());
                assertEquals(activity.getString(R.string.analyser), bouton.getText().toString());
                assertTrue(champ.isShown());
                assertTrue(bouton.isShown());
            });
        } finally {
            scenario.close();
        }
    }

    @Test
    public void exempleArnaqueRemplitLeChampSansAppelerLeServeur() {
        ActivityScenario<MainActivity> scenario = ActivityScenario.launch(MainActivity.class);
        try {
            scenario.onActivity(activity -> {
                View chipArnaque = activity.findViewById(R.id.chipArnaque);
                EditText champMessage = activity.findViewById(R.id.etMessage);

                assertNotNull(chipArnaque);
                assertNotNull(champMessage);
                chipArnaque.performClick();
                assertEquals(
                        activity.getString(R.string.texte_exemple_arnaque),
                        champMessage.getText().toString());
            });
        } finally {
            scenario.close();
        }
    }
}
