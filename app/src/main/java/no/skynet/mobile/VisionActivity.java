package no.skynet.mobile;

import android.Manifest;
import androidx.activity.ComponentActivity;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Button;
import android.graphics.Color;
import android.util.Size;
import androidx.annotation.NonNull;
import androidx.camera.core.CameraSelector;
import androidx.camera.core.ImageAnalysis;
import androidx.camera.core.ExperimentalGetImage;
import androidx.camera.core.Preview;
import androidx.camera.core.ImageProxy;
import androidx.camera.lifecycle.ProcessCameraProvider;
import androidx.camera.view.PreviewView;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import com.google.common.util.concurrent.ListenableFuture;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.TextRecognizer;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;
import com.google.mlkit.vision.objects.ObjectDetection;
import com.google.mlkit.vision.objects.defaults.ObjectDetectorOptions;
import com.google.mlkit.vision.objects.ObjectDetector;
import com.google.mlkit.vision.objects.DetectedObject;
import com.google.mlkit.vision.face.FaceDetection;
import com.google.mlkit.vision.face.FaceDetector;
import com.google.mlkit.vision.face.FaceDetectorOptions;
import com.google.mlkit.vision.face.Face;
import com.google.mlkit.vision.barcode.common.Barcode;
import com.google.mlkit.vision.barcode.BarcodeScanner;
import com.google.mlkit.vision.barcode.BarcodeScannerOptions;
import com.google.mlkit.vision.barcode.BarcodeScanning;
import com.google.mlkit.vision.label.ImageLabel;
import com.google.mlkit.vision.label.ImageLabeler;
import com.google.mlkit.vision.label.ImageLabeling;
import com.google.mlkit.vision.label.defaults.ImageLabelerOptions;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicBoolean;

public class VisionActivity extends ComponentActivity {
  private static final int CAMERA_PERMISSION = 8101;
  private PreviewView preview;
  private TextView results;
  private ExecutorService analyzer;
  private TextRecognizer textRecognizer;
  private ObjectDetector objectDetector;
  private FaceDetector faceDetector;
  private BarcodeScanner barcodeScanner;
  private ImageLabeler imageLabeler;
  private volatile long lastUiUpdate = 0L;
  private final AtomicBoolean frameInFlight = new AtomicBoolean(false);

  private int dp(int n) { return (int)(n * getResources().getDisplayMetrics().density + .5f); }

  @Override public void onCreate(Bundle state) {
    super.onCreate(state);
    getWindow().setStatusBarColor(Color.rgb(5,12,22));
    getWindow().setNavigationBarColor(Color.rgb(5,12,22));
    analyzer = Executors.newSingleThreadExecutor();
    textRecognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
    ObjectDetectorOptions objectOptions = new ObjectDetectorOptions.Builder()
      .setDetectorMode(ObjectDetectorOptions.STREAM_MODE)
      .enableClassification()
      .build();
    objectDetector = ObjectDetection.getClient(objectOptions);
    FaceDetectorOptions faceOptions = new FaceDetectorOptions.Builder()
      .setPerformanceMode(FaceDetectorOptions.PERFORMANCE_MODE_FAST)
      .setClassificationMode(FaceDetectorOptions.CLASSIFICATION_MODE_ALL)
      .build();
    faceDetector = FaceDetection.getClient(faceOptions);
    barcodeScanner = BarcodeScanning.getClient(new BarcodeScannerOptions.Builder().build());
    imageLabeler = ImageLabeling.getClient(ImageLabelerOptions.DEFAULT_OPTIONS);

    LinearLayout root = new LinearLayout(this);
    root.setOrientation(LinearLayout.VERTICAL);
    root.setPadding(dp(12),dp(10),dp(12),dp(12));
    root.setBackgroundColor(Color.rgb(5,12,22));
    TextView title = new TextView(this);
    title.setText("SKYNET VISION");
    title.setTextColor(Color.WHITE);
    title.setTextSize(24);
    root.addView(title);
    TextView note = new TextView(this);
    note.setText("On-device OCR · objektkategorier · ansiktsuttrykkssignaler. Ingen identifisering av personer eller slutninger om følelser.");
    note.setTextColor(Color.LTGRAY);
    root.addView(note);
    preview = new PreviewView(this);
    root.addView(preview, new LinearLayout.LayoutParams(-1,0,1f));
    results = new TextView(this);
    results.setTextColor(Color.rgb(120,255,155));
    results.setTextSize(14);
    results.setPadding(dp(8),dp(10),dp(8),dp(10));
    results.setText("Kamera venter på tillatelse.");
    root.addView(results);
    Button back = new Button(this);
    back.setText("Tilbake til SKYNET");
    back.setOnClickListener(v -> finish());
    root.addView(back);
    setContentView(root);

    if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
      startCamera();
    } else {
      ActivityCompat.requestPermissions(this, new String[]{Manifest.permission.CAMERA}, CAMERA_PERMISSION);
    }
  }

  @Override public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, @NonNull int[] grantResults) {
    super.onRequestPermissionsResult(requestCode, permissions, grantResults);
    if (requestCode == CAMERA_PERMISSION && grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) startCamera();
    else if (results != null) results.setText("Kameratilgang ble avslått. Du kan aktivere den i Android-innstillingene.");
  }

  private void startCamera() {
    ListenableFuture<ProcessCameraProvider> future = ProcessCameraProvider.getInstance(this);
    future.addListener(() -> {
      try {
        ProcessCameraProvider provider = future.get();
        Preview cameraPreview = new Preview.Builder().build();
        cameraPreview.setSurfaceProvider(preview.getSurfaceProvider());
        ImageAnalysis imageAnalysis = new ImageAnalysis.Builder()
          .setTargetResolution(new Size(640,480))
          .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
          .build();
        imageAnalysis.setAnalyzer(analyzer, this::analyze);
        provider.unbindAll();
        provider.bindToLifecycle(this, CameraSelector.DEFAULT_BACK_CAMERA, cameraPreview, imageAnalysis);
        results.setText("SKYNET Vision aktiv · analysen skjer på enheten.");
      } catch (Exception e) {
        results.setText("Kunne ikke starte kamera: " + e.getClass().getSimpleName());
      }
    }, ContextCompat.getMainExecutor(this));
  }

  @ExperimentalGetImage
  private void analyze(ImageProxy proxy) {
    if (!frameInFlight.compareAndSet(false, true)) { proxy.close(); return; }
    android.media.Image media = proxy.getImage();
    if (media == null) { frameInFlight.set(false); proxy.close(); return; }
    InputImage input = InputImage.fromMediaImage(media, proxy.getImageInfo().getRotationDegrees());
    AtomicInteger remaining = new AtomicInteger(5);
    StringBuilder report = new StringBuilder();
    Runnable finishOne = () -> {
      if (remaining.decrementAndGet() == 0) {
        proxy.close();
        frameInFlight.set(false);
        long now = System.currentTimeMillis();
        if (now - lastUiUpdate > 900) {
          lastUiUpdate = now;
          String value = report.length() == 0 ? "Ingen tydelige funn i dette bildet." : report.toString();
          runOnUiThread(() -> { if (!isFinishing()) results.setText(value); });
        }
      }
    };
    textRecognizer.process(input)
      .addOnSuccessListener(text -> {
        String found = text.getText();
        if (found != null && !found.trim().isEmpty()) synchronized(report) { report.append("TEKST: ").append(found.substring(0, Math.min(220, found.length()))).append("\n"); }
      }).addOnCompleteListener(task -> finishOne.run());
    objectDetector.process(input)
      .addOnSuccessListener(objects -> {
        synchronized(report) {
          for (DetectedObject object : objects) {
            if (!object.getLabels().isEmpty()) report.append("OBJEKT: ").append(object.getLabels().get(0).getText()).append("\n");
          }
        }
      }).addOnCompleteListener(task -> finishOne.run());
    barcodeScanner.process(input)
      .addOnSuccessListener(codes -> {
        synchronized(report) {
          for (Barcode code : codes) {
            String value = code.getRawValue();
            report.append("KODE: ").append(code.getFormat()).append(value == null ? "" : " · " + value.substring(0, Math.min(100, value.length()))).append("\n");
          }
        }
      }).addOnCompleteListener(task -> finishOne.run());
    imageLabeler.process(input)
      .addOnSuccessListener(labels -> {
        synchronized(report) {
          for (ImageLabel label : labels) {
            if (label.getConfidence() >= 0.55f) report.append("BILDEKLASSE: ").append(label.getText()).append(" · ").append(Math.round(label.getConfidence()*100)).append("%\n");
          }
        }
      }).addOnCompleteListener(task -> finishOne.run());
    faceDetector.process(input)
      .addOnSuccessListener(faces -> {
        synchronized(report) {
          for (Face face : faces) {
            Float smile = face.getSmilingProbability();
            report.append("ANSIKT: registrert");
            if (smile != null) report.append(" · smilindikator ").append(Math.round(smile * 100)).append("%");
            report.append(" · dette beskriver ikke personens følelser").append("\n");
          }
        }
      }).addOnCompleteListener(task -> finishOne.run());
  }

  @Override protected void onDestroy() {
    super.onDestroy();
    if (analyzer != null) analyzer.shutdown();
    if (textRecognizer != null) textRecognizer.close();
    if (objectDetector != null) objectDetector.close();
    if (faceDetector != null) faceDetector.close();
    if (barcodeScanner != null) barcodeScanner.close();
    if (imageLabeler != null) imageLabeler.close();
  }
}
