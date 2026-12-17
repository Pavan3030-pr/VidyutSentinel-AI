package in.vidyut;

import java.time.Duration;
import java.util.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

@RestController
@RequestMapping("/api/v1")
public class InspectionApi {
    private final RestClient client;

    public InspectionApi(RestClient.Builder builder, @Value("${ml.port:8000}") int port) {
        var factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofSeconds(2));
        factory.setReadTimeout(Duration.ofSeconds(6));
        client = builder.baseUrl("http://127.0.0.1:" + port).requestFactory(factory).build();
    }

    private Snapshot load() {
        try {
            return Objects.requireNonNull(client.get().uri("/demo/ranking?limit=329")
                .retrieve().body(Snapshot.class));
        } catch (RuntimeException e) {
            throw new Unavailable();
        }
    }

    @GetMapping("/transformers")
    public Snapshot list() { return load(); }

    @GetMapping("/transformers/{id}")
    public Map<String,Object> detail(@PathVariable String id) {
        var snapshot = load();
        var asset = snapshot.ranking().stream().filter(a -> a.asset_id().equals(id))
            .findFirst().orElseThrow(NoSuchElementException::new);
        return Map.of("dataMode",snapshot.data_mode(),"asset",asset,
            "interpretation","Relative inspection priority. Failure probability is unavailable.");
    }

    @GetMapping("/inspection-plan")
    public Snapshot.Plan plan(@RequestParam(defaultValue="20") int budget) {
        if (budget < 1 || budget > 329) throw new IllegalArgumentException();
        return load().plan(budget);
    }

    @GetMapping("/quality")
    public Map<String,Object> quality() {
        var s = load();
        return Map.of("dataMode",s.data_mode(),"total",s.candidate_count(),
            "observed",s.candidate_count()-s.unknown(),"needsData",s.unknown(),
            "reviewQueue",s.ranking().stream().filter(a -> !a.scored()).map(Snapshot.Asset::asset_id).toList(),
            "modelStatus",s.model_status(),"fieldValidated",false);
    }

    static class Unavailable extends RuntimeException {}

    @ExceptionHandler(Unavailable.class)
    @ResponseStatus(HttpStatus.SERVICE_UNAVAILABLE)
    public Map<String,String> unavailable() {
        return Map.of("error","No valid ranking available. Retry when the ML service is ready.");
    }

    @ExceptionHandler(NoSuchElementException.class)
    @ResponseStatus(HttpStatus.NOT_FOUND)
    public Map<String,String> unknown() { return Map.of("error","Unknown transformer"); }

    @ExceptionHandler({IllegalArgumentException.class, MethodArgumentTypeMismatchException.class})
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public Map<String,String> invalid() { return Map.of("error","Use a whole number from 1 to 329."); }
}
