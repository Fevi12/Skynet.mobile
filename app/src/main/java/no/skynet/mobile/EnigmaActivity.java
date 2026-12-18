package no.skynet.mobile;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.widget.*;
import java.util.Locale;

public class EnigmaActivity extends Activity {
  private EditText input;
  private TextView output,stats;
  private static final String ABC="ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  private static final String[] ROT={"EKMFLGDQVZNTOWYHXUSPAIBRCJ","AJDKSIRUXBLHWTMCQGZNPYFVOE","BDFHJLCPRTXVZNYEIWGAKMUSQO"};
  private static final String REF="YRUHQSLDPXNGOKMIEBFZCWVJAT";
  private int dp(int n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
  @Override public void onCreate(Bundle b){
    super.onCreate(b);
    LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(dp(14),dp(12),dp(14),dp(14));root.setBackgroundColor(Color.rgb(5,12,22));
    TextView title=new TextView(this);title.setText("SKYNET ENIGMA LAB");title.setTextColor(Color.WHITE);title.setTextSize(23);root.addView(title);
    TextView note=new TextView(this);note.setText("Historisk pedagogisk Enigma I-modell · rotorer I-II-III · reflektor B · start AAA · ingen plugboard. Ikke bruk til moderne sikker kryptering.");note.setTextColor(Color.LTGRAY);root.addView(note);
    input=new EditText(this);input.setTextColor(Color.WHITE);input.setHintTextColor(Color.GRAY);input.setHint("Skriv tekst eller chiffertekst");input.setMinLines(3);input.setGravity( top());root.addView(input);
    Button run=new Button(this);run.setText("Krypter / dekrypter");run.setOnClickListener(v->{String text=machine(input.getText().toString());output.setText(text);stats.setText(frequency(text));});root.addView(run);
    output=new TextView(this);output.setTextColor(Color.rgb(120,255,155));output.setTextIsSelectable(true);output.setPadding(0,dp(12),0,dp(12));root.addView(output);
    stats=new TextView(this);stats.setTextColor(Color.LTGRAY);root.addView(stats);
    Button back=new Button(this);back.setText("Tilbake");back.setOnClickListener(v->finish());root.addView(back);setContentView(root);
  }
  private int top(){return android.view.Gravity.TOP;}
  private int pos(char c){return ABC.indexOf(c);}
  private int through(int x,int rotor,boolean reverse){
    String wiring=ROT[rotor];int offset=0; // ring and start settings are fixed to A in this teaching build
    int shifted=(x+offset)%26;
    if(!reverse)return (wiring.charAt(shifted)-'A'+26-offset)%26;
    int idx=wiring.indexOf(ABC.charAt(shifted));
    return (idx+26-offset)%26;
  }
  private String machine(String text){
    int left=0,mid=0,right=0;StringBuilder out=new StringBuilder();
    for(char raw:text.toUpperCase(Locale.ROOT).toCharArray()){
      if(raw<'A'||raw>'Z'){out.append(raw);continue;}
      // Enigma double-step: middle rotor steps at its notch E; right rotor notch V.
      boolean middleAtNotch=(mid==4),rightAtNotch=(right==21);
      if(middleAtNotch)left=(left+1)%26;
      if(middleAtNotch||rightAtNotch)mid=(mid+1)%26;
      right=(right+1)%26;
      int x=pos(raw);
      x=shiftForward(x,right,2);x=shiftForward(x,mid,1);x=shiftForward(x,left,0);
      x=REF.charAt(x)-'A';
      x=shiftReverse(x,left,0);x=shiftReverse(x,mid,1);x=shiftReverse(x,right,2);
      out.append(ABC.charAt(x));
    }
    return out.toString();
  }
  private int shiftForward(int x,int offset,int rotor){int shifted=(x+offset)%26;int mapped=ROT[rotor].charAt(shifted)-'A';return (mapped-offset+26)%26;}
  private int shiftReverse(int x,int offset,int rotor){int shifted=(x+offset)%26;int mapped=ROT[rotor].indexOf(ABC.charAt(shifted));return (mapped-offset+26)%26;}
  private String frequency(String text){
    int[] counts=new int[26];int total=0;for(char c:text.toUpperCase(Locale.ROOT).toCharArray())if(c>='A'&&c<='Z'){counts[c-'A']++;total++;}
    StringBuilder b=new StringBuilder("BOKSTAVFREKVENS (A–Z) · "+total+" bokstaver\n");
    for(int i=0;i<26;i++)if(counts[i]>0)b.append(ABC.charAt(i)).append(": ").append(String.format(Locale.ROOT,"%.1f%%",100.0*counts[i]/Math.max(1,total))).append("   ");
    return b.toString();
  }
}
