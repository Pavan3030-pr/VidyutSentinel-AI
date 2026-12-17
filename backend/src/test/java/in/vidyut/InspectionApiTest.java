package in.vidyut;

import java.util.*;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import org.springframework.web.client.RestClient;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

class InspectionApiTest {
    private List<Snapshot.Asset> rows() {
        return new ArrayList<>(IntStream.rangeClosed(1,329).mapToObj(i ->
            new Snapshot.Asset("DEMO-%04d".formatted(i),i,1.1,50.,49.,1.,
                List.of("PEAK_ABOVE_RATING"),"observed","engineer_triage")).toList());
    }

    @Test void tiesAndBounds() {
        var s = new Snapshot("synthetic",329,"fitted_snapshot",0,rows());
        assertTrue(s.plan(20).tieAtBoundary());
        assertEquals(20,s.plan(20).aboveRatingSelected());
        assertFalse(s.plan(329).tieAtBoundary());
        assertThrows(IllegalArgumentException.class, () -> s.plan(0));
        assertThrows(IllegalArgumentException.class, () -> s.plan(330));
    }

    @Test void rejectWrongModeAndCounts() {
        assertThrows(IllegalArgumentException.class, () -> new Snapshot("private",329,"fitted_snapshot",0,rows()));
        assertThrows(IllegalArgumentException.class, () -> new Snapshot("synthetic",329,"fitted_snapshot",1,rows()));
    }

    @Test void rejectRepeatedAsset() {
        var list=rows();
        list.set(2,list.get(1));
        assertThrows(IllegalArgumentException.class, () -> new Snapshot("synthetic",329,"fitted_snapshot",0,list));
    }

    @Test void unavailableDoesNotInventRanking() throws Exception {
        var mvc=MockMvcBuilders.standaloneSetup(new InspectionApi(RestClient.builder(),0)).build();
        mvc.perform(get("/api/v1/inspection-plan")).andExpect(status().isServiceUnavailable())
            .andExpect(jsonPath("$.selected").doesNotExist());
    }
}
